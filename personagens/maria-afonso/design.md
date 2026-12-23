# Maria Afonso, "a Fornada" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir das medidas da primeira dupla: o Modelador mede o corpo pronto e
mantém as folgas. Números de tela são calculados; o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Uma porta branca no meio da rua."** A maior das mulheres, de frente, com um pano claro do peito ao joelho e dois metros de pá
atravessados. Ela não ameaça: ocupa. O carimbo de pão no peito é a casa que ela teve com o João.

## 1. Silhueta e leitura
- **Forma base: retângulo alto.** Ombro, cintura e barra quase da mesma largura; nada de cintura marcada.
- **Elemento marcante:** folha clara de 460 de largura, cruzada por uma vara comprida que acaba num **disco**.
- **Proporção:** 1,76 m, ~7,5 cabeças, humano real, forte de carregar farinha. Busto discreto sob dois panos.
- **Assimetria:** disco da pá à frente-esquerda; ponta do cabo atrás-direita; pontas do lenço de tamanhos diferentes; marca de mão
  enfarinhada na coxa direita; remendo no avental à direita.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Avental, peito ao joelho | 25 × 29 px | 39 × 46 px | alargar até 500; nunca escurecer o pano |
| Paleta da pá, Ø 310 | 17 × 13 px | 26 × 21 px | girar a face para cima; Ø até 330 |
| Cabo da pá | 2 px de espessura, 1,8 m de ponta a ponta | 3 px | clarear a crista da madeira, nunca engrossar |
| Lenço, claro sobre ombro médio | 11 px | 17 px | escurecer o ombro 10% |
| Faixa cor de côdea sob o avental | 11 px de altura | 17 px | subir a barra do avental até z 540 |

**Valores** (luminância linear; chão 0,03 a 0,05): farinha 0,64; linho 0,46; madeira 0,32; pele 0,32; côdea 0,20; couro 0,07; cabelo
0,06. O avental é o ponto mais claro dos dez (o velo do Estêvão tem 0,55).

### Por que não se confunde com a primeira dupla, nem em cinza
| | Maria | Constança | Estêvão |
|---|---|---|---|
| Cabeça vista de cima | **clara, redonda, sem aba** | disco de palha Ø 336 | escura |
| Tronco | **claro na frente, médio dos lados** | escuro | claro com faixa escura no meio |
| Contorno | retângulo | ampulheta com dois gomos | quadrado de velo |
| Barra | **tornozelo, z 170**; avental no joelho | canela, z 230, clara | meia coxa, pernas à vista |
| Pose | **reta, de frente**, vara de 1,8 m de lado a lado | inclinada, mão à frente | machado curto subindo na diagonal |
| Rosto | orelhas e pescoço à mostra | envolto no lenço | barba |

## 2. Corpo
- 45 anos. Ombros largos, braço cheio e firme, pescoço forte, mão grande. Quadril largo, mas o ombro ganha.
- **Rosto simples:** redondo, nariz curto e largo, olheira leve, linha do riso funda, boca que cansou de dar ordem. Três assimetrias:
  pálpebra direita mais baixa, canto esquerdo da boca mais fundo, nariz 2 para a direita. Nada do nariz nem do queixo dos Gil.
- **Pele** corada de forno: bochecha, nariz e antebraço mais vermelhos. Farinha seca nas costas da mão e no antebraço, até 60 abaixo do
  cotovelo. Rugosidade 0,55 a 0,65; onde há farinha, 0,90. Unha curta.
- **Cabelo** castanho com fios cinza: aparece 25 na testa, nas têmporas e na nuca. O coque é volume do lenço.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Camisa de linho** | 1,5 / 3 | gola fechada 18 acima do vestido; a manga sai por baixo da do vestido e **vira por cima dela** | cordão na gola |
| 2 | **Saia de baixo** | 2,5 | só a barra: 20 à vista (z 150 a 170), 80 escondidos | presa à saia do vestido |
| 3 | **Vestido, corpo** | 3 / 7 | reto, sem cintura; ruga curta da axila ao busto; ombro caído 15 | por cima da cabeça |
| 4 | **Vestido, saia** | 3 / 20 ou mais da perna | barra em z 170, 600 de largura; **10 pregas só atrás e dos lados**, 20 de fundo; frente lisa sob o avental | franzido sob a tira do avental |
| 5 | **Rolo da manga** | rolo de 60 × 18 | **claro**: é a camisa virada sobre o vestido, 3 voltas, acima do cotovelo; 3 rugas apertadas acima dele | o próprio aperto |
| 6 | **Avental enfarinhado** | 2 / 8 a 15 | ver abaixo | alça no pescoço; tira na cintura, laço atrás |
| 7 | **Lenço com nó na nuca** | 2 / 5 | ver abaixo | o nó |
| 8 | **Sapatos** | sola 5, corpo 2,5 / 5 | fechados, cano de 95, bico largo; farinha na costura | tira com nó por fora |
| 9 | **Carimbo de pão** | Ø 70 × 45 | na frente do peito, z 1180 | cordão de linho de 3 no pescoço |

### O avental (a peça principal)
- **Peito:** 300 de largura no alto (z 1372), 380 na altura do busto. Faz **ponte** sobre o busto, sem marcar. O alto cede 12 no meio, do
  peso do pano. Alça de linho de 22 em volta do pescoço, por baixo da gola da nuca.
- **Cintura** em z 1080: tira de 26 que franze o pano 25 acima e abaixo; laço atrás, com duas pontas de 240 e 190.
- **Saia:** dá a volta até 100° de cada lado e deixa uma faixa de vestido de ~160 atrás. Barra em z 500, reta, com a ponta esquerda 25
  mais baixa. **Três pregas de peso** que nascem da tira em x -150, +20 e +170 e morrem antes da barra. Entre elas, pano calmo.
- **Beirada** de 14 virada, com pesponto cru; a parede de 2 mais a dobra dão 5 à vista. Avesso mais escuro.
- **Remendo** de 120 × 90 na barriga, à direita, onde ela apoia o cabo para meter pão. Pano de linho mais escuro, ponto em cruz.
- **Farinha** é pó, não tinta: mais densa na barriga e na borda da tira, uma marca de mão na coxa direita, quase nada na barra. Entra
  na trama e some no fundo da prega.

### O lenço
- Quadrado de 750 dobrado: borda reta e baixa na testa (duas dobras), passa **por trás das orelhas**, aperta sobre o coque e dá nó na
  nuca. Pescoço livre: é o contrário do lenço da Constança.
- Nó de 60 × 42 × 34, em z 1565, com três voltas. Duas pontas: esquerda de 230, direita de 190, 70 de largura, com uma prega e ponta torcida.
- Quatro rugas de tração saem do nó e morrem acima da orelha. É delas que vem a cara de pano apertado.

### Gola: não repetir a fresta
A borda de dentro da camisa **já nasce como fundo do vão**: desce 45 por dentro e entra até 30, encostando no pescoço, com os mesmos pesos
da pele que está ali. A pele escondida recua 6. Vale para cheia, leve e `_mixamo.fbx`. Aqui o pescoço está nu, então é o ponto mais
exposto da dupla. **Teste:** cabeça a 40° para cada lado e 25° para baixo, de frente, a 60° e de costas: sem fundo à vista e sem pele no linho.

## 4. Pá de forno
Comprimento **2050**, toda de madeira, ~1,7 kg (calculado). `s` é a distância a partir do pé do cabo. **Equilíbrio em s ≈ 1300.**

| Parte | Medida |
|---|---|
| **Cabo** | s 0 a 1740; oval de 34 × 30, pé arredondado de Ø 38; curva natural de 10 |
| **Pescoço** | s 1620 a 1780: achata de Ø 34 para 62 × 14 e corre 120 por baixo da paleta |
| **Emenda** | três cravilhas de madeira Ø 9, 2 salientes, em triângulo |
| **Paleta** | Ø **310**, 18 no meio; chanfro de 60 até **7 na borda**; centro em s 1895; tábua única, com veio ao comprido |
| **Uso** | arco da frente chamuscado, 25 de largura; dois dentes de até 4; uma racha fina de 70 que para na cravilha; farinha nos poros |

**Mãos** (centro da palma, a partir do pé): parada, direita 500 e esquerda 950; andar e correr, 500 e 900; golpe, direita 180 e
esquerda 350. A direita é a mão de `sec_arma`: no golpe **ela corre no cabo**; a esquerda é o trilho por onde ele passa.

**Não vira pá de coveiro:** nada de ferro, disco redondo e fino, face virada para cima. **Nem lança:** sem ponta.

## 5. Carimbo de pão
Disco de castanheiro Ø 70 × 14 com cabinho de 31 × Ø 18 e furo para o cordão. Na face, sulcos de 2,5: um risco no meio e três traços de
cada lado, uma metade para ela e outra para o João. Sem letra. Cantos lisos de mão; massa seca no fundo do sulco.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `farinha` | #DCD0B4 | dominante: avental | o forno aceso |
| `codea` | #A8703F | secundária: vestido | côdea de pão |
| `linho` | #C0B394 | lenço, camisa, rolos, alça e tira do avental, cordão | o que se lava |
| `madeira` | #B59468 | pá; carimbo em `madeira__carimbo`, mais escuro | |
| `couro` | #6A4429 | sapatos | |
| `pele` | #BF8F72 | corpo | corada de forno |
| `cabelo` | #54402F | cabelo, sobrancelha | |
| `olhos` | #5B4A38 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Linho do avental | #DCD0B4 | #E9DFC8 | #A89A7C | 0,93 | 0 | fio irregular de 1,3; pesponto cru; mais liso na barriga (0,86) | `linho`, com `hessian_230` |
| Pó de farinha | #F0E8D6 | — | — | 0,97 | 0 | máscara na crista do fio e nas mãos; sem brilho, sem relevo alto | por código, **novo** |
| Avesso do avental | #B5A88B | #C2B699 | #7F745B | 0,95 | 0 | igual, mais escuro | `linho` |
| Lã côdea | #A8703F | #B98250 | #6B4424 | 0,96 | 0 | sarja de 1,8; desbotada nos ombros; poeira só nos 60 da barra; avesso #593820 | `pano`, com `caban` |
| Linho do lenço e rolos | #C0B394 | #CFC4A8 | #8E8267 | 0,92 | 0 | testa mais lisa e escura; volta do rolo puída | `linho` |
| Cabo da pá | #B59468 | #C8AA7E | #7E6140 | 0,76; pega **0,46** | 0 | veio ao longo; pega #8F6E45 em s 120 a 1000 | `madeira` |
| Paleta | #C9B48E | #DACAA8 | #8C7350 | 0,88 | 0 | veio levantado pelo calor, 0,6; arco queimado **#4F3826**, 0,95 | `madeira`, máscara nova |
| Carimbo | #7A5230 | #96693F | #4A3019 | 0,62; quina **0,40** | 0 | encerado pela mão; massa seca #D8C9A4 no sulco | `madeira` |
| Couro do sapato | #6A4429 | #8E6540 | #3C2415 | 0,60; quina 0,42 | 0 | vinco no peito do pé; farinha na costura | `couro` |
| Pele | #BF8F72 | #CFA287 | #A2664C | 0,60; com farinha 0,90 | 0 | poro; nó dos dedos; corado de forno | `pele_base`, `mao`, `rosto` |
| Cabelo | #54402F | #7C6A58 | #2C2018 | 0,70 | 0 | fio na direção da mecha, um em seis cinza | `cabelo` |

- **Ela não tem metal**, e é de propósito: a pá é só madeira. O contraste vem de pó fosco, linho, lã, madeira polida, madeira queimada e couro.
- Na primeira dupla a luz quente empurrou o ruivo uns 3° para o vermelho. Pinte a côdea 3° para o amarelo, senão ela encosta no ruivo,
  que é dos Gil. No render, matiz de 26 a 32.
- O avental não pode estourar: no preview, a parte mais clara fica abaixo de 92% do branco e as pregas continuam visíveis.

## 7. Pose parada
Reta e de frente: pés a 420, pontas 12° para fora, joelhos a 6°, ombros abertos, queixo nivelado. **A pá atravessa a rua:** cabo quase
deitado, 30° virado para a frente e caindo 8° para a esquerda dela, face do disco para cima.

| Ponto | Posição | Conta |
|---|---|---|
| Palma direita (s 500) | (-265, -130, 985) | a ~430 do ombro direito: cotovelo dobrado ~90°, para fora e para trás |
| Palma esquerda (s 950) | (121, -353, 922) | a ~570 do ombro esquerdo; **alcance estimado de 600**: cotovelo a ~35° |
| Pé do cabo (s 0) | (-694, 118, 1055) | passa 130 ou mais à frente do cotovelo direito |
| Centro do disco (s 1895) | (931, -821, 791) | |
| Cabo na frente da barriga (x 0) | (0, -283, 942) | folga ao avental: 40 ou mais |

Ocupa ~1,8 m de lado e ~1,1 m de fundo. **Se a esquerda não alcançar**, aproxime as palmas (esquerda até s 900) antes de mexer no tronco: a
frente chapada é a leitura dela. Os alvos são o centro da palma, já com o raio do cabo (17), como em `comum/pose.palma`.

## 8. Ações
30 quadros por segundo.
| Ação | Quadros | Corpo | A pá |
|---|---|---|---|
| `idle-loop` | 104 | respira fundo; troca o peso devagar; no meio, olha de lado para o vizinho | a mão esquerda corre 40 no cabo e volta, como na boca do forno; o disco sobe e desce 15, dois quadros atrasado |
| `walk-loop` | 34 | passo largo e pesado, tronco reto, quadril baixo | gira para 40° à frente e cola na cintura: palmas em (-285, -70, 965) e (18, -324, 909). Largura cai para ~1,55 m. O disco nunca desce de z 650 |
| `run-loop` | 22 | corre reta, passo curto, avental batendo nos joelhos | mesma pega, 50 mais alta e firme contra a barriga; o disco balança até 60. **Não troca de mão nem vira para trás**, para a mistura com o andar não arrastar o cabo |
| `attack` | 48 | ver abaixo | |
| `hit` | 16 | dobra sobre a pá, um pé atrás; olha por cima do ombro direito, para o lado do forno; endireita | o cabo sobe e apara; o disco cai 250 e volta |
| `death` | 74 | ver abaixo | |
| `alert` | 72 | ergue o queixo e procura fumo no ar (1–16); a mão esquerda larga o cabo e **enxuga a palma no avental** (24–38); olha por cima do ombro (40–52); retoma | a **borda do disco pousa no chão** (18–22, cabo a ~38°) para a direita não segurar sozinha; sobe em 54–64 |

### `attack`: estocada e giro
| Quadros | O que acontece | Palmas e disco |
|---|---|---|
| 1–9 | recua o peso para o pé direito, tronco abre 30°; o cabo aponta reto para a frente; **a direita corre de s 500 para 180** | direita (-300, 150, 1050); esquerda em s 620, (-225, -281, 1012); disco ~1,53 m à frente |
| 10–12 | segura, um tempo curto | |
| 13–16 | passo de 380 com o pé esquerdo; empurra com quadril e costas: **mete o pão**. Acerto no **16** | direita (-70, -560, 1000); esquerda em s 350, (-63, -729, 988); disco a **~2,27 m à frente, z 880** |
| 17–19 | trava com o peso no pé da frente; o cabo **gira 95° sobre si mesmo**, da esquerda para a direita dela | o disco passa de roda a risca: é a leitura do giro visto de cima |
| 20–25 | alavanca: varre 45° para a **esquerda dela** e tira o outro do caminho | direita (-150, -330, 1010); esquerda em s 600, (146, -626, 981) |
| 26–48 | desfaz o giro, recolhe o pé, a direita volta a s 500 | a varrida já acaba do lado da parada: a volta é curta e desacelera |

Dano de 14 a 16; empurrão, sem dano, de 20 a 25. Cancelável do 38. O disco percorre ~0,75 m na estocada e ~1,3 m na varrida.

### `death`: a parede cai para a frente
| Quadros | O que acontece |
|---|---|
| 1–10 | leva o golpe parada; a borda do disco bate no chão e ela se apoia no cabo como em bengala |
| 11–24 | as mãos escorregam; joelho direito no 17, esquerdo no 23. A saia assenta em volta |
| 25–33 | a mão esquerda larga e procura o carimbo; o cabo tomba para a **esquerda** dela e bate no 36, quica uma vez, para no 42 |
| 34–54 | senta nos calcanhares, a mão direita vai ao chão (40) e ela desce de frente, devagar: barriga, peito, rosto virado para a direita |
| 55–74 | braço relaxa; o carimbo rola e fica à vista junto do ombro esquerdo; a saia murcha até o 68 e **para**; últimos quadros imóveis |

Sem sangue. A folha clara some embaixo dela e sobra a côdea escura: a luz da rua apaga. Pá no chão, paralela ao corpo, à esquerda, sem
cruzar pernas nem braços. Ocupa até 2,2 × 1,2 m, com a pá.

## 9. Ossos extras e encaixes
**Doze** além dos 52, o teto do grupo para saia longa:
- `sec_arma` (mão direita); `sec_lenco` (**filho de `Head`**: o nó vai com a cabeça); `sec_carimbo` (filho de `Spine2`, gira em volta da gola);
- `sec_saia_F1/E1/D1/T1` (z 790) e `F2/E2/D2/T2` (z 505), como na Constança;
- `sec_avental`, filho de `sec_saia_F1`: só abre **para fora**, até 25°, para o avental não parecer colado na saia.

**Para cair sobre as pernas na `death`:**
- Saia e avental usam **a mesma função de pesos**; o avental só soma o osso dele nos 250 da barra. Assim o pano claro nunca entra no escuro.
- Os `F1..T1` aceitam giro e posição; os `F2..T2`, giro, posição e **escala** (0,3 a 1,35): ajoelhada, a barra encurta e deita em vez de virar tubo.
- O avental é um **pano aberto**, sem costura atrás: na queda, os lados escorrem para o chão, cada um por si.
- Simular com `comum/saia.py`, com os oito ossos da saia. Meta: perna fora do pano 0 em repouso e até 25 em trânsito.

**Encaixes para troca:** cabeça (sai o lenço, entra calota de cabelo preso), peito (avental), braços, pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, mãos, cabeça | `corpo.Corpo`, `mao_antebraco`, `cabeca`, `olhos` | alvos, tom e rosto dela; **orelhas e nuca à vista** (a Constança as esconde) |
| Vestido, corpo e mangas | `roupa.casca_pano`, `manga` | corte reto, sem franzido de cinto |
| Vestido, saia; barra de baixo | `roupa.Saia`, `malha_saia` | pregas só atrás e dos lados (`calma`), barra a z 170 |
| Rolo da manga | `roupa.rolo_manga` | é de linho e cobre o fim da manga do vestido |
| Gola | `roupa.gola` | borda funda de nascença: `desce` 45 e anel de dentro no pescoço |
| **Avental** | `malha.grade`, `beirada_virada`, `saia.Saia` (animação) | **peça nova**: pano aberto com peito, alça, tira e laço. Fazer com parâmetros: o do Domingos sai da mesma base |
| **Lenço com nó na nuca** | `panos.lenco` para a parte justa; `queda` como base das pontas | outra abertura (atrás da orelha), **nó de três voltas**, duas pontas |
| Sapatos | `roupa.calcado`, `no` | cano 95, bico largo |
| Remendo | `roupa.remendo`, `pintura.cruz` | — |
| **Pá**, **carimbo** | `estudio/props_base.py`, `montar.de_prop` | peças novas |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |
| Pintura | `pintura.linho`, `pano`, `couro`, `cabelo`, `pele_base` | pó de farinha; borda queimada |

## 11. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Pregas do avental e da saia, nó e pontas do lenço, laço, disco com chanfro | malha | malha simples |
| Rolo com voltas, cravilhas, dentes e racha da pá, sulco do carimbo | malha | relevo |
| Rugas do lenço, franzido, beirada, pesponto, remendo | relevo e cor; remendo em malha | cor |
| Farinha, marca de mão, chamuscado, veio | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| A maior, ombros largos, plantada de frente | retângulo de 1,76 m, pose reta, pá de lado a lado | baralho de formas: só ela é retângulo |
| Avental enfarinhado, mangas, lenço atrás | folha clara de z 1372 a 500; rolo claro; nó na nuca | avental de linho branco; mulheres no forno, séc. XIV |
| Carimbo de pão no pescoço | disco Ø 70 com duas metades | carimbos de forno comunitário, Montemor-o-Novo |
| Estocada e giro do cabo | a direita corre até o pé, o disco vira de roda a risca | enfornar: o pão desliza da pá na horizontal |

## Orçamento
Cheia: **17 100** de 18 000. Leve: **4 480** de 5 000. Por peça no `design.json`. O que sobrar vai para a barra do avental e o nó do lenço.

## Notas para o Modelador
**Essencial, nesta ordem:** avental que pende, com pregas e beirada; pá com disco fino; lenço apertado com nó; rolos claros; saia reta e
pesada; carimbo.
**Pode simplificar:** meias (não aparecem), camisa (só gola e rolos), laço na leve.
**Não incluir:** cinto, bolso, ferro na pá, decote, renda, avental só de cintura, saia arregaçada, chapéu, sujeira na frente do avental.
**Corpo:** se sair magra ou atlética, some alvos de ombro e tronco antes de subir `weight`. Se o rosto engordar, `weight` até 0,62.
**T-pose:** a pá fica deitada ao longo de Y, na altura da mão, face para cima: não muda a altura medida.
