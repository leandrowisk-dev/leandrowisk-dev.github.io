# Sancha Rodrigues, "a Garça" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Uma ave parada no raso."** Comprida, em cima de uma perna, o pescoço esticado para ouvir. A túnica é do irmão morto: larga no ombro, reta, gasta de mato. O arco é um pau
de olmo curto, sem enfeite, atravessado à frente dela.

## 1. Silhueta e leitura
- **Forma base: traço vertical** cortado por uma diagonal, o arco. Túnica reta até o joelho, duas pernas finas com um vão no meio.
- **Elemento marcante:** a diagonal clara do arco, do joelho direito até acima do ombro esquerdo, e a cabeça nua cor de cobre.
- **Proporção:** 1,75 m, ~7,6 cabeças. A mais alta das mulheres a par da Maria, com metade da largura.
- **Assimetria:** peso na perna **esquerda**, joelho direito mole; arco à esquerda, aljava à direita; cabeça virada.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Túnica | 24 × 34 px | 37 × 53 px | |
| Arco em diagonal | ~59 px de comprido, 1,5 px de grosso | ~92 px, 2 px | clarear a madeira; lâmina até 34 de largura |
| Cabeça nua | 10 px, cobre sobre pele clara | 16 px | |
| Trança | 2,5 × 26 px, **só de costas ou de lado** | 4 × 41 px | engrossar até 54 |
| Vão entre as pernas | 7 px | 11 px | afastar os pés mais 40 |
| Aljava com penas | 5 × 16 px | 8 × 25 px | clarear as penas das flechas |

De frente a trança fica escondida pelo corpo. Quem a identifica desse lado é o arco e a cabeça descoberta.

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,44; pena 0,33; pele 0,32; madeira do arco 0,28; cabelo 0,21; túnica **0,17**, crista 0,25; calça 0,12; couro 0,07.

### Não é elfa de fantasia
| Fantasia | Sancha |
|---|---|
| Corpete, atilhos, couro justo | túnica de homem, reta, 25 mais larga em cada ombro, **sem cintura marcada**; cinto frouxo na anca |
| Bota até a coxa, braçadeira, capa | sapato baixo gasto, manga atada com fio, nenhuma capa |
| Arco comprido e recurvo, com talha | pau curto quase reto, com nós da madeira e pega de tira velha |
| Aljava às costas, cheia | saco de couro baixo na anca, seis flechas |
| Orelha em ponta, diadema, cabelo solto e brilhante | orelha **redonda** e um pouco aberta, risca ao meio, trança seca com fios fugidos |
| Pena espetada no cabelo | pena pendurada na ponta da trança, 150 |
| Rosto liso de modelo | nariz comprido e queimado, olheira, lábio gretado |

### Por que não se confunde com os onze já desenhados, nem em cinza
| | Sancha | Quem poderia confundir | O que separa |
|---|---|---|---|
| Venâncio | alto, com haste | capuz claro sobre saia preta até o chão | pernas à vista, cabeça nua; arco inclinado, mais baixo que ela |
| Lacaio | magro, haste comprida | disco de junco, ossos claros | nenhuma massa nos ombros; tronco inteiro coberto |
| Martim | comprido e estreito | **disco de palha**, garfo à frente | cabeça de 10 px contra 27 |
| Maria | mesma altura | parede clara, pá redonda | metade da largura; valor 0,17 contra 0,64 |
| Constança | cabelo da mesma família | quadril largo, disquinho de palha, 1,63 m | sem chapéu, sem saia |
| Afonso | vigia ao lado dela | gota baixa com capuz | 250 mais alta que ele na pose; reta |
| Estêvão, Pero, Domingos, Catarina, Guiomar | — | largos ou curvados | ela é a única estreita **e** direita |

## 2. Corpo
- 25 anos, comprida, seca, ossuda de fome antiga e forte de andar: antebraço e panturrilha marcados, ombro direito um pouco mais cheio, de puxar o arco. Pouco peito, quadril
  estreito. **Nada disto é mostrado:** a túnica cai direita por cima.
- **Rosto simples:** comprido, maçã alta, nariz comprido e direito, boca pequena e fechada, olhos cinza. Assimetrias: olho direito um pouco mais fechado, de fazer pontaria; orelha
  esquerda mais aberta; risca do cabelo 6 fora do meio.
- **Pescoço** comprido, à vista: precisa de clavícula e tendão bons.
- **Cabelo:** risca ao meio, puxado para trás das orelhas até a nuca; dali a **trança** de três, 550 de comprido, 48 de largura em cima e 26 na ponta, 11 cruzes, por dentro das
  costas. Fios fugidos nas têmporas e na nuca. Cabeça inteira, sem pano nenhum.
- **Pele** clara, queimada no nariz, na nuca e nas costas da mão. Rugosidade 0,60 a 0,68.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Calça** | 2,5 / 3,5 | lã, justa; rugas atrás do joelho e no tornozelo | cordão escondido |
| 2 | **Camisa** | 2 / 10 | linho; punho com 30 à vista, 25 na gola, um dedo nas fendas da túnica; barra em z 620 | cordão na gola |
| 3 | **Túnica do irmão** | 3 / ver abaixo | a peça principal | pela cabeça |
| 4 | **Sapatos** | sola 5, corpo 2,5 / 5 | cano 70, bico redondo, gastos de lado | tira de couro |
| 5 | **Cinto** | 24 × 3 | couro, **frouxo e baixo**, z 1030 à esquerda e 990 à direita, onde a aljava puxa | nó, ponta de 120 |
| 6 | **Aljava** | 3 | seção 5 | duas tiras ao cinto |

### A túnica (a peça principal)
- Lã batida, lisa, musgo amarelado. **Barra em z 500**, meio do joelho; 430 de largura no ombro e **440 na barra**: quase um tubo.
- **Aberta dos dois lados**, de z 880 à barra: dois panos, frente e costas. É por ali que a perna passa e que se vê a calça.
- Ombro caído 25 de cada lado, com a cava no braço. Manga larga até meio antebraço; a **esquerda** é apertada por um fio de linho enrolado três vezes, para a corda do arco não a
  apanhar.
- O cinto baixo faz sobrar 25 de pano na cintura. Quatro dobras compridas na frente e quatro atrás, que nascem do ombro e do peito, não de franzido.
- Dois remendos: cotovelo direito, 90 × 70; coxa esquerda, junto à fenda, 110 × 80, mais novo que o pano. Barra puída em 200 atrás, sem rasgo pendurado.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, de linho: fundo de 45, entra até 30, pele recuada 6, pesos da pele. É a gola **mais à vista** do grupo: não há lenço nem capuz. **Teste:** cabeça a 40° para cada
lado e 25° para cima e para baixo, na cheia, na leve e no `_mixamo.fbx`.

## 4. Arco
### Medidas, com a corda posta
| Parte | Medida |
|---|---|
| Comprimento | **1250** de ponta a ponta |
| Pega | 100, secção 28 × 30, tira de couro velha em espiral |
| Lâminas | 30 × 20 junto à pega, 14 × 11 na ponta; costas arredondadas, dois nós da madeira, uma falha de casca |
| Entalhes | dois cortes de 4 na ponta, sem chifre nem metal |
| Corda | linho torcido, Ø 5 (o dobro do real, para se ver); **150** da pega; meio reforçado em 80 |

Curva única e simples, um D raso. Sem contracurva.

### Ossos do arco
| Osso | Pai | Pivô | O que faz |
|---|---|---|---|
| `sec_arco` | `mixamorig:LeftHand` | centro da pega, 26 para o lado do polegar | leva o arco inteiro; na `death` larga a mão |
| `sec_arco_cima`, `sec_arco_baixo` | `sec_arco` | a 90 do centro da pega | dobram as lâminas; peso de 0 a 100% entre 90 e 350 |
| `sec_corda` | `sec_arco` | meio da corda | anda até os dedos |

A corda tem anel de vértices só nas pontas (100% da ponta da lâmina) e três no meio (100% `sec_corda`): fica sempre **reta** entre os dedos e as pontas. O comprimento dela não muda se
as lâminas dobrarem isto (calculado):
| Corda à pega | Cada lâmina gira | Ponta da lâmina: altura, recuo |
|---|---|---|
| 150 (repouso) | 0° | 625; 150 |
| 325 | 4,8° | 611; 195 |
| 400 | 8,1° | 600; 224 |
| **500 (puxada cheia)** | **12,9°** | 580; 267 |

## 5. Flechas e aljava
- **Flecha:** 650, haste Ø 9 de madeira clara, três penas cinza de 90 × 14, **ponta romba** de madeira, um cilindro de 22 × 48 com a face chata. É para derrubar sem furar.
- **Aljava:** saco de couro mole, 460 × 95 × 60, mais estreito em baixo, boca revirada. À **direita**, baixa: boca em (-225, -70, 1010), fundo em (-248, 137, 600), inclinada para trás.
  Seis flechas saem 190 para fora, em leque pequeno.

### A flecha da mão: aparece e some, sem física
- É a única com osso: `sec_arma`, filho de `RightHand`. **Origem no entalhe da corda, +Z para a ponta.** Mantém a regra do grupo: a arma da direita está em `sec_arma`.
- **Escondida** (escala 0,001) em `idle`, `walk`, `run`, `hit` e `alert`. Grave a chave nas cinco: se o exportador a descartar por ser constante, aparece uma flecha na mão.
- **Aparece no 4 do `attack`**, em degrau, com a mão já fechada nas penas e a haste **dentro da aljava**, alinhada com as outras. Ninguém vê o aparecimento.
- **Sai no 22**, em degrau: chave 1 no 21, 0,001 no 22. No 22 o jogo cria `flecha.glb` com a **posição e o giro de `sec_arma`**: a origem é a mesma, não há salto.
- **Ponto:** entalhe em **(-40, -170, 1455)**, ponta em (-40, -820, 1455). **Direção (0; -1; 0)**, nivelada; com alvo, do entalhe ao alvo. Velocidade sugerida: 35 m/s.
- `flecha.glb`: 140 triângulos, atlas de 128.

## 6. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `musgo` | #7A7340 | dominante: túnica | o irmão, o mato; cor só dela |
| `terra` | #6B5E4E | calça | |
| `linho` | #BDB094 | camisa, corda, fios | |
| `madeira` | #B08A57 | arco e flechas | |
| `couro` | #5F4632 | aljava, cinto, sapatos, pega | |
| `cabelo` | #A8743A | cabelo e trança | acento quente |
| `pena` | #9A9C9E | pena de garça; penas das flechas | o Afonso |
| `pele` | #BC8F72 | corpo | |
| `olhos` | #64645C | olhos | |

Cinza da pena e dos olhos é neutro: nada de verde-água. O cabelo é cobre claro, amarelo ao lado do ruivo #8F4A30 dos Gil.

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã da túnica | #7A7340 | #958C54 | #434022 | 0,94 | 0 | trama fechada de 1,4; desbotada no ombro #8B8350; poeira nos 60 da barra; avesso #56512E | `pano`, com `caban` |
| Remendos | #8C7A55 | #A3906A | #51462F | 0,94 | 0 | outro pano, ponto à vista | `pano`, `cruz` |
| Lã da calça | #6B5E4E | #83745F | #3B342B | 0,95 | 0 | elástica, risco de espinho no joelho | `la_aberta` |
| Linho | #BDB094 | #CEC2A8 | #847962 | 0,90 | 0 | fio de 1,2 | `linho`, com `hessian_230` |
| Madeira do arco | #B08A57 | #C7A473 | #6E5130 | 0,55; junto à pega 0,40 | 0 | veio ao comprido, dois nós, casca #5A4532 numa falha | `madeira` |
| Haste e ponta da flecha | #B08A57 | #C7A473 | #6E5130 | 0,65 | 0 | ponta amassada, mais escura | `madeira` |
| Couro da aljava | #5F4632 | #7E5F45 | #35261A | 0,64; boca 0,45 | 0 | mole, vincos, riscos de silva | `couro`, com `fabric_leather_02` |
| Pena | #9A9C9E | #B9BBBC | #5F6164 | 0,60 | 0 | raque clara, barbas a 35° | por código, **novo** |
| Cabelo | #A8743A | #C6935A | #5F3E1C | 0,62 | 0 | risca, fios soltos; trança em relevo e malha | `cabelo` |
| Pele | #BC8F72 | #CFA488 | #966851 | 0,64 | 0 | nariz e nuca #B0755C; olheira #A07A68; sarda leve no nariz | `pele_base`, `mao`, `rosto` |

Cinco materiais que se separam sem cor: lã batida, linho, madeira com lustro de mão, couro mole, pena. **Nenhum metal**: é a única do grupo.

## 7. Pose parada
Peso na perna **esquerda**, quase esticada; joelho direito a 16°, pé direito 150 à frente, a tocar só com a ponta. Quadril sobe 3° à esquerda. Costas direitas, **pescoço esticado**, cabeça virada 20°
para a esquerda e um pouco deitada: o ouvido vai primeiro. Antebraço esquerdo à frente com o arco atravessado, corda para fora. Mão direita pousada na boca da aljava, cotovelo aberto.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±165, 0, 1396) | estimado |
| Palma esquerda (pega) | (250, -290, 1060) | a ~452 do ombro: 76% do alcance de 597 |
| Direção do arco, para cima | (0,42; 0,25; 0,87) | ponta de cima (598, -32, 1535), de baixo (72, -345, 445), já com os 150 de recuo da corda |
| Meio da corda | (333, -191, 991) | virada 45° para fora e para baixo: ~100 do antebraço |
| Palma direita | (-265, -90, 1030) | a ~390 do ombro: 65% |

Ocupa **0,85 m** de lado e 0,75 de fundo. A diagonal inclina-se para trás em cima: se o arco se inclinar para a frente, fica apontado à câmera e desaparece.

## 8. Ações
30 quadros por segundo. Largura em `walk-loop` e `run-loop`: ~0,85 e ~0,70 m (teto 1,1).
| Ação | Quadros | Corpo | Arco e aljava |
|---|---|---|---|
| `idle-loop` | 96 | quase nada: respira; no ~30 a cabeça **deita** para ouvir, e só no ~44 os olhos vão; volta no 70 | dois dedos correm as penas das flechas |
| `walk-loop` | 30 | passada comprida de 680, pé pousado de fora para dentro, tronco parado; ~1,4 m/s | arco na diagonal, a balançar 30; trança atrasa 4 quadros |
| `run-loop` | 18 | passo de 1000, tronco 14° à frente; os dois panos da túnica abrem; ~3,3 m/s | arco deitado ao longo da corrida, à esquerda; a direita segura a boca da aljava; trança a voar |
| `attack` | 50 | ver abaixo | |
| `hit` | 16 | encolhe o pescoço, ombro esquerdo à frente; passo curto para trás e volta à perna esquerda | arco recolhe ao peito, corda para fora |
| `alert` | 84 | ouve primeiro: cabeça deitada para a direita, olhos parados (1–18). Levanta a **mão direita aberta**, à altura do ombro: silêncio (20–44). Só então olha (46) e aponta com dois dedos (52–62) | arco sobe 80 |
| `death` | 76 | ver abaixo | |

### `attack`: tira, encaixa, puxa, solta
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–4 | a mão direita, que já está na aljava, sobe às penas e fecha; o pé direito começa a recuar | direita (-215, -155, 1180) |
| 5–10 | tira a flecha a direito, ao longo da aljava; pé direito 260 atrás; o corpo vira-se 30° para a direita | direita (-200, -250, 1560); a ponta sai da boca no 10 |
| 11–14 | a flecha cai para a frente por fora do ombro, sem passar pela cara, e o arco sobe ao encontro dela. **Encaixa no 14** | esquerda (-30, -480, 1300); encaixe (-40, -330, 1312) |
| 15–20 | num gesto só, o braço esquerdo empurra e o direito puxa; corpo a 60°; cabeça para o alvo | cheia no 20 |
| 20–22 | segura um quadro. **Solta no 22** | esquerda **(-30, -670, 1440)**; encaixe **(-40, -170, 1455)**; direita (-62, -115, 1448) |
| 23–27 | a corda volta em 1 quadro, passa 12 e para no 26; o arco avança 30; a mão direita voa para trás 100 | direita (-150, 10, 1440) |
| 28–38 | baixa o arco, recolhe o pé esquerdo meio passo, já a olhar para o lado | |
| 39–50 | volta ao peso na perna esquerda; a mão acha a aljava sem olhar | volta ao lugar de partida |

Em 22 quadros (0,73 s) a mão desenha um só arco: anca, orelha, arco, queixo. É o que se lê a 52°, mais o corpo que vira de estreito para comprido: braço e flecha dão ~0,8 m à frente
do peito. Cancelável do 28. "Muda de lugar a cada tiro" é do jogo: emendar o `walk-loop` para trás a partir do 30.

**A corda não toca em nada** (calculado, com o arco inclinado 12° para a direita em cima):
| Entre | Folga |
|---|---|
| Corda puxada e queixo | ~60; ao nariz ~80 |
| Mão direita e pescoço | ~35 |
| Corda puxada e manga esquerda, junto ao ombro | ~40 |
| Corda puxada e peito | 45 ou mais: o corpo está de lado |
| Corda solta e antebraço esquerdo | **~20, a mais apertada**; cotovelo esquerdo com 12° de dobra, virado para fora |

Puxada **curta, até a frente do queixo**, não até a orelha: um arco de 1250 não pede mais, e a corda fica longe do rosto. O Animador mede estas cinco folgas do 14 ao 27; mínimo final:
10 ao antebraço, 25 ao resto.

### `death`: a perna em que ela confiava
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe empurra-a para trás; recua um passo, como sempre, e fica numa perna só |
| 9–14 | segura-se em pé, direita, sobre a esquerda; a mão esquerda abre e o **arco cai** à frente dela |
| 15–24 | o joelho esquerdo cede; ela desce a girar para a esquerda; o arco bate no 20, salta 60 e para no 27 |
| 24–34 | anca esquerda no 24, mão esquerda no 26, costas no 32; a cabeça pousa no 34 |
| 30–46 | o braço direito, que ia à aljava, acaba **estendido no chão acima da cabeça**; os joelhos ficam dobrados para a esquerda, um sobre o outro |
| 36–48 | a aljava escorrega para o chão, do lado direito; **uma** flecha desliza 300 para fora e para |
| 44–60 | a trança veio por cima do ombro esquerdo; a mão esquerda procura-a e fecha-se na pena (60) |
| 61–76 | a cabeça cai para a esquerda, para esse lado (64); **tudo parado** do 66 em diante |

**Repouso:** atravessada, cabeça para +X e pés para -X; peito para cima e anca de lado, joelhos para -Y: um **Z comprido**, com um braço esticado além da cabeça. Ponto mais alto, a anca,
em z **até 340** (estimado). Rosto à vista, trança cor de cobre atravessada no peito, arco paralelo ao corpo, a 600 da anca, à frente dos joelhos. Sem sangue. Ocupa 1,8 × 0,75 m; com o arco, até
1,8 × 1,3.

**As mortes já usadas e onde esta entra:** Estêvão, lado direito, esticado; Constança, de lado para a frente, saia em volta; Maria, de frente, reta, pá ao lado; Domingos, de costas,
estreito, sob o couro; Martim, lado esquerdo, encolhido; Pero, lado esquerdo, escorregado de sentado; Catarina, de costas, em estrela; Guiomar, de frente, sobre a tampa; Afonso, de frente em
corrida, sob a capa. **Sancha:** de costas e **torcida**, joelhos para um lado e braço para o outro. É a mais comprida e a única que segura alguma coisa no fim.

## 9. Ossos extras e encaixes
**Doze** além dos 52, o teto:
- `sec_arma` (mão **direita**: a flecha); `sec_arco`, `sec_arco_cima`, `sec_arco_baixo`, `sec_corda` (mão **esquerda**); `sec_aljava` (filho de `Hips`);
- **trança:** `sec_tranca1` (filho de `Head`, pivô na nuca, z 1550), `2` (z 1380), `3` (z 1200, leva a pena);
- **túnica:** `sec_saia_FE1`, `FD1` (pano da frente, meio para cada perna) e `T1` (costas), pivô em z 1000. Um nível basta: o pano tem 500 abaixo do cinto e abre dos lados.

**Comportamento:**
- **Trança:** barreira nas costas da túnica (8 de folga) e nos ombros. No `attack` o corpo vira 60° e ela abre até 25°: não pode passar para a frente, onde está a mão que puxa. Limites: 35°,
  45°, 50°.
- **Túnica no `walk` e `run`:** a coxa empurra o seu meio pano; o de trás voa até 35° na corrida. Pela fenda **vê-se a calça**, e é o esperado. Meta: perna fora do pano na frente e atrás, 0.
- **Na `death`:** o pano da frente cai com as coxas para a esquerda e deita no chão até 150; o de trás fica por baixo, até 10 dentro do chão. Escala de 0,6 a 1,1.
- **Aljava:** só balança para fora, até 18°. Na corrida a mão segura-a.

**Encaixes para troca:** cabeça, peito, braços, pernas, pés, arma (a flecha, em `sec_arma`) e, a mais, **mão esquerda** (o arco). Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto; pescoço e orelhas à vista |
| **Cabelo** | `mechas.calota`, `plantar`, `pentear`, `tira`, `sobrancelhas` | risca ao meio e **trança de três** em malha |
| Gola, camisa | `cabeca_pano.Gola`, `roupa.casca_pano`, `manga` | punho e fenda |
| **Túnica** | `roupa.casca_pano`, `Saia`, `malha_saia`, `beirada_virada`, `remendo` | fendas dos lados, sem cintura |
| Pano nas ações | `saia.Saia`, um nível | — |
| Calça, sapatos, cinto | `roupa.calca`, `calcado`, `cinto`, `no` | calça mais justa; cinto inclinado |
| **Arco, flechas, aljava, pena** | `estudio/props_base.py`; `pintura.couro`, `texturas.madeira` | peças novas |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, lenço, chapéu, saia de baixo, rolo de manga.

## 11. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Dobras e fendas da túnica, sobra na cintura, trança, arco, corda, ponta romba, aljava | malha | malha simples; trança com 6 cruzes |
| Seis flechas na aljava | malha, três penas cada | quatro, penas em cruz |
| Pena de garça | malha de 24 triângulos, ligeiramente curva | malha de 8 |
| Nós da madeira, fio na manga, remendos, vincos do couro | relevo | cor |
| Fios fugidos, sardas, olheira | poucas mechas em malha; cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Alta, estreita, numa perna só; escuta antes de olhar | peso à esquerda; cabeça deita no 30, olhos no 44 | baralho de formas: só ela é estreita e direita |
| Túnica até o joelho, calça justa, aljava baixa: roupa do irmão | tubo de lã largo no ombro, fendas, saco na anca | caçadoras de arco num livro inglês do séc. XIV |
| Pena de garça no cordão da trança | 150, cinza, na ponta; é o que ela segura na morte | — |
| Ponta romba, na cabeça | cilindro de madeira de 22 | pontas rombas de caça |

## Orçamento
Cheia: **16 350** de 18 000. Leve: **4 280** de 5 000. Por peça no `design.json`. O que sobrar vai para o cabelo.

## Notas para o Modelador
**Essencial, nesta ordem:** corpo estreito e túnica reta; arco em diagonal, claro; cabelo bem feito, porque não há nada a tapá-lo; vão entre as pernas; pescoço comprido; aljava baixa com penas.
**Pode simplificar:** camisa sob a túnica, fundo da aljava.
**Não incluir:** corpete, atilhos, braçadeira, capa, capuz, orelha em ponta, recurva, ponta de ferro, faca, joia, decote, sangue, osso.
**Corpo:** quero ombro de quem trabalha e magreza de quem passa fome, não de modelo. Confira o pescoço: comprido, sem parecer deformado.
**T-pose:** arco em pé na mão esquerda, corda para o corpo, de z ~770 a ~2020: **passa da cabeça**. O inspetor mede a malha inteira, por isso exporte a T-pose com o arco deitado ao longo de Y, a z ~1395.
A flecha fica ao longo de Y na direita, em escala 1.
