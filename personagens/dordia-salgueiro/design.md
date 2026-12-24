# Dórdia Salgueiro, "a Ladainha" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Um lençol de pé, com duas mãos."** O pano com que cobria os defuntos sem lençol cobre-a agora a ela. De cima é um sino claro e quieto, com uma fenda escura, uma
chama e duas palmas. Quando chama, o sino abre as asas, e aí é preciso correr.

## 1. Silhueta e leitura
- **Forma base: sino fechado.** Cabeça e ombros num só pano, que cai a prumo até o joelho. Embaixo, um palmo de saia escura e dois pés.
- **Elemento marcante:** a maior peça de linho do jogo, partida à frente por uma **fenda escura**; duas mãos à mostra; um ponto amarelo.
- **A silhueta dobra de largura quando ela chama:** 0,70 m parada, **1,25 m** com os braços abertos. É o aviso.
- **Proporção:** 1,60 m, ~7,3 cabeças, magra. O pano é grande; ela não.
- **Assimetria:** vela à esquerda; tabuinhas só do lado direito e no fundo do colar, cordel nu do esquerdo; matraca à direita.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Sino de linho | 41 × 56 px | 64 × 88 px | nada mais salva a leitura |
| Sino aberto, a chamar | **74 px** de largura | 115 px | baixar as mãos 40, para o pano abrir mais |
| Fenda escura | 14 a 19 px de largura | 22 a 30 px | escurecer o vale do vestido |
| Mãos | 2 manchas de 5 × 4 px | 8 × 6 px | mais antebraço de fora |
| Prato e chama | 8 × 6 px, com 1 a 2 px amarelos | 12 × 9 px | chama até 22 × 46; o jogo dá a luz |
| Tabuinhas | pontos claros em fila, ~2 px | 3 px | crista mais clara |
| Lista na borda do véu | fio de 1 px | 1 px | lista de 14 |

**Valores** (luminância linear; chão 0,03 a 0,05): chama própria; cera 0,56; linho **0,48**, crista 0,60, vale 0,19; pele 0,32; tabuinhas 0,31; barro 0,19; lista 0,16; vestido
**0,12**. O linho fica abaixo da farinha da Maria (0,64), que continua a mais clara.

**Pano claro grande vira massa de gesso.** O que o salva: fundo das pregas a 0,20 **na cor**, lista escura na borda, sombra pintada sob o queixo e atrás dos braços.

### Os quatro novos, lado a lado
Egas e Senhorinha ainda não estão desenhados: as linhas deles são o que este design lhes reserva.

| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Soeiro**, 1,85 m | **meia-lua de um lado só** e disco escuro de Ø 380 | couro cru claro #B39272, sobre túnica cinza de pedra | vara lisa de 2,35 m **deitada no ombro**, em diagonal para trás, com pano tijolo na ponta alta |
| **Dórdia**, 1,60 m | **sino claro fechado**, com uma fenda escura na frente; vira asas de 1,25 m quando chama | linho cru #C4B797 | **nenhuma**: duas mãos abertas e um ponto amarelo |
| **Egas**, 1,88 m | **retângulo largo até o chão**, o maior do mapa, com um arco de estanho de ombro a ombro | vinho | haste grossa e riscada de ~2 m, **com um peso redondo pendurado** e ponta de ferro |
| **Senhorinha**, 1,70 m | **triângulo claro** com um ponto branco no meio, saia escura embaixo | palha, sobre vestido escuro | vara curta (~1,85 m), escura, grossa e nodosa, **em pé à frente do corpo**, sem pano |

### Por que não se confunde com os outros, nem em cinza
| | Dórdia | Quem poderia confundir | O que separa |
|---|---|---|---|
| **Venâncio** | clara **até o joelho**, sem nada na mão além da vela | capuz claro e curto sobre saia preta, cajado a prumo com crânio | proporção trocada: nele o claro é um quarto da altura, nela dois terços; rosto à luz; amarelo, nunca verde-água |
| Maria | pano que cobre a cabeça e os ombros, partido por fenda **escura** | folha clara só na frente, disco na ponta da pá | na Maria o meio é claro e as costas são cor de côdea; nela é o contrário |
| Guiomar | sino **claro** e curto | sino **escuro** até o chão, véu só nas costas, roda | valor trocado |
| Pero | em pé, simétrica | lombo claro deitado, touca à frente | postura e mangual |
| Lacaio | pano que cai a prumo, cabeça coberta | disco de junco nos ombros, crânio e risco aceso, duas pernas finas | sem disco, sem vão entre as pernas |
| Senhorinha | cabeça e corpo da **mesma** cor, até o joelho | cabeça branca num triângulo que acaba na cintura | comprimento, e a vara |

## 2. Corpo
- 48 anos, magra: ombro estreito, clavícula marcada, mão comprida. Costas direitas de quem canta. Sem busto marcado: o vestido é reto.
- **Rosto simples:** comprido, maçã alta, boca larga de lábio fino, olheira funda, sobrancelha reta. Assimetrias: pálpebra direita mais pesada, canto esquerdo da boca mais baixo, nariz um pouco para a
  direita.
- **Cabelo** castanho a ficar cinza: 20 à mostra na testa, risca ao meio. O resto não existe.
- **Pele** de andar ao vento. Mãos com pingo de cera seca. Rugosidade 0,60 a 0,66.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Sapatos** | sola 6, corpo 2,5 / 5 | cano 75, sola de muita légua | tira com nó |
| 2 | **Vestido, corpo** | 3 / 8 | lã escura, reto, manga **justa até o punho** | por cima da cabeça |
| 3 | **Vestido, saia** | 3 / 20 ou mais da perna | da cintura a z 110; 640 de largura e 560 de fundo na barra; roda de 2,1 m; dez pregas | franzido sob o cinto |
| 4 | **Cinto** | 24 × 3 | z 970, aperta 6 | nó à esquerda |
| 5 | **Matraca** | — | no quadril direito; ver seção 4 | duas laçadas curtas no cinto |
| 6 | **Colar** | cordel Ø 4 | por fora do vestido, por baixo do véu; ver seção 4 | nó na nuca |
| 7 | **Véu largo** | 2 / ver abaixo | a peça principal | dois pontos numa tira de linho escondida, junto à testa |

A manga escura é de propósito: contra ela a mão clara solta-se do corpo.

### O véu (a peça principal)
- Linho cru grosso, um pano só, **~0,75 kg (calculado)**: cai a prumo e não voa.
- Nasce na testa, 25 acima da sobrancelha, **deixa ver o rosto inteiro e a risca do cabelo**, assenta nos ombros e cai até **z 470 na frente e 440 atrás**, à altura do joelho.
- **Larguras:** ombros 470, cotovelo 640, barra 700; 520 de fundo. Roda de 1,75 m, sem contar a abertura.
- **Aberto na frente:** 150 no pescoço, 240 na cintura, 320 na barra. Nada o fecha.
- **Doze pregas largas** que nascem nos ombros e na nuca, desiguais, 40 de fundo na barra. Três rugas curtas da têmpora para trás.
- **Borda:** beirada virada de 14 com pesponto e **duas listas castanhas de tear**, de 9, a 34 e a 52 da borda, em toda a volta. Desenham o sino contra o chão.
- Avesso #8C8066 e parede na barra.
- **Uma dobra marcada em cruz**, de lençol guardado dobrado em quatro: vinco de 1 em relevo e um tom mais claro. É o que diz "lençol".
- **Não vira freira nem fantasma:** nada no queixo, nada sobre o rosto, nenhum halo, nenhuma cruz, nenhuma transparência.

**Como preparar a malha para os braços:**
1. As mãos saem pela abertura da frente. **A borda pousa no antebraço**, 160 antes do punho, com 4 a 8 de folga.
2. Desenhe o véu com os braços **a meio caminho entre a pose parada e a de chamar**, e leve-o à T-pose com `corpo.desfazer`. Assim o erro reparte-se. Em T-pose ele fica estendido sobre os braços: é o esperado.
3. Faixa sobre o braço, de 90 de largura: `Arm` e `ForeArm` até 60%. Daí para baixo só `sec_veu_E` e `sec_veu_D`. Nunca mais de 35% de mudança de peso entre duas linhas.
4. Linhas de malha a cada 45 entre z 1330 e 1000; a cada 90 daí à barra.
5. Na nuca, 40 de pano a mais em duas rugas: é o que cede quando a cabeça vira. Alto da cabeça 100% `Head`; passagem de 130 até `Spine2`.
6. **Prova em quatro poses** antes de detalhar: parada, a chamar, empurrão, deitada. Nenhuma aresta com mais de 1,6 vez o comprimento; véu a 5 ou mais dos ombros; nenhum canto dentro das costas.

### Gola: não repetir a fresta
O vestido sobe até a base do pescoço: `cabeca_pano.Gola` em lã, 12 de altura, fundo de 45, entra até 30, pele escondida recuada 6. Forro escuro do véu até a gola (`comum/avesso.py`).
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. Vela, colar e matraca
### Prato e vela
| Parte | Medida |
|---|---|
| **Prato** | barro, Ø **130** × 22, parede de 5, borda virada; lasca de 12 na borda |
| **Vela** | cera amarela, Ø 28 × 52, torta 4°, poça de cera de Ø 70 e dois escorridos |
| **Pavio e chama** | pavio 8; chama em gota, **18 × 40**, sólida e opaca, com emissão |

- **~0,35 kg (calculado).** Assenta na palma esquerda, com os dedos meio abertos à volta: a mão continua aberta.
- **`sec_prato`:** origem na palma esquerda. **Fica nivelado no mundo** em todas as ações, até 4° de inclinação; no `attack` e na corrida, até 8°.
- **`sec_chama`:** origem no pavio. Tremula por escala (0,85 a 1,15 na altura) e inclina-se até 25° contra o movimento. Apaga com escala **0,001**, em 4 quadros.
- **Chama amarela de cera**, #FFC766, com o pé mais laranja. Nenhum halo na malha: a luz é do jogo. Folga da chama ao linho: **90 ou mais**, sempre.

### Colar das nove casas
- Cordel de linho torcido, laço comprido: da nuca à barriga, fundo em **z 900**, 150 de largura, dentro da fenda.
- **Nove tabuinhas** de castanho, de 40 a 54 × 26 × 6, furadas em cima, cada uma de recorte um pouco diferente. **Uma marca queimada em cada**, de traço simples: escada, garfo, roda, dois riscos, casa, meia-lua, seta,
  xis, pente. Só na textura e sem letra: ela não lê.
- **Seis no lado direito e três no fundo. O lado esquerdo é cordel nu**, 300, para as que faltam. A falta tem de se ver.
- ~0,12 kg. Pende a prumo a 10 a 20 do vestido; atraso de 3 quadros; não toca o cinto nem a matraca.

### Matraca
Tábua de 210 × 95 × 16 com cabo curto e um batente de pau de 120. **O batente está atado com uma tira de linho**, para não soar: ela não a usa na luta. ~0,3 kg. No quadril direito, inclinada para trás, com 20 ou mais da
mão. **Atada curta, não balança:** não tem osso, vai com `Hips`. Meio escondida pela borda do véu.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `linho` | #C4B797 | dominante: véu; listas em `linho__lista`, cordel e tira em `linho__cordel` | o lençol dos sem lençol |
| `burel` | #675F58 | secundária: vestido, mangas | luto de ofício |
| `chama` | #FFC766 | **acento** com emissão | |
| `cera` | #D9C48E | vela, pingos | |
| `barro` | #A8694A | prato | |
| `madeira` | #B98F5C | tabuinhas; matraca em `madeira__matraca` | as casas dos roçadores |
| `couro` | #5A4030 | cinto, sapatos | |
| `pele` | #BC9078 | corpo | |
| `cabelo` | #6E655D | cabelo, sobrancelha | |
| `olhos` | #4A3D32 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Linho do véu | #C4B797 | #D6CAAC | #847859 | 0,92 | 0 | fio irregular de 1,4, com nós; vinco de dobra em cruz; borda de baixo com pó #A89B7E nos 40; avesso #8C8066 | `linho`, com `hessian_230` |
| Lista de tear | #7E6E58 | #948470 | #554937 | 0,93 | 0 | mesma trama, só cor, com borda serrilhada de fio | na mesma pintura, **nova** |
| Lã do vestido | #675F58 | #7F766D | #38332F | 0,95 | 0 | sarja de 1,6; cotovelo mais liso; pó nos 70 da barra; avesso #3B3632 | `pano`, com `caban` |
| Barro do prato | #A8694A | #BF8160 | #6C3F2B | 0,78; borda 0,60 | 0 | marcas de roda finas; mancha de fogo #5A4338 | por código, **novo** |
| Cera | #D9C48E | #E8D7A8 | #A98F5A | **0,36** | 0 | escorrida, lisa; mais clara junto à chama | por código, **nova** |
| Chama | #FFC766 | #FFE6A8 | #F09A3C | 1,0 | 0 | lisa; emissão 4,0 | — |
| Castanho das tabuinhas | #B98F5C | #CFA975 | #75562F | 0,66 | 0 | veio fino; quina gasta de dedos 0,45; marca queimada #3A281A, funda 0,8 | `madeira` |
| Matraca | #7B5E41 | #957657 | #493623 | 0,62; cabo 0,42 | 0 | amassados do batente | `madeira` |
| Cordel | #A89B7E | #BFB295 | #6F654F | 0,88 | 0 | duas pernas torcidas; escuro onde os dedos passam | `linho` |
| Couro | #5A4030 | #7C5B45 | #33231A | 0,60; quina 0,42 | 0 | bico raspado, sola gasta | `couro`, com `fabric_leather_02` |
| Pele | #BC9078 | #CBA38C | #946553 | 0,62 | 0 | olheira #96705F; mão com veia; pingo de cera | `pele_base`, `mao`, `rosto` |
| Cabelo | #6E655D | #968C82 | #403933 | 0,70 | 0 | risca ao meio; um fio em três cinza | `cabelo` |

Seis superfícies que se separam sem cor: linho com nó, lã de sarja, cera lisa, barro fosco, madeira queimada, couro. **Sem metal.**

## 6. Pose parada
Pés a 200, joelhos a 5°, direita. Cabeça 4° para baixo e olhos no inimigo. **As duas mãos à frente, à altura da cintura, palmas para cima**, a esquerda com a vela. O véu pende dos ombros e pousa nos antebraços.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±150, 0, 1276) | estimado |
| Palma esquerda | (145, -320, 1000) | a ~423 do ombro: 78% do alcance de 540 |
| Prato, por cima da palma | fundo em z 1012, chama de z 1094 a 1134 | nivelado |
| Palma direita, vazia | (-165, -300, 975) | a ~425 do ombro |
| Cotovelos | abertos, a 60 ou mais do tronco | fazem o sino mais largo |

Ocupa **0,70 m** de lado e 0,62 de fundo.

## 7. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. A mão da vela manda: em todas, o prato é a última coisa a mexer.
| Ação | Quadros | Segundos | Corpo | Véu, colar e chama |
|---|---|---|---|---|
| `idle-loop` | 110 | 3,63 | respira fundo, de cantora; do 50 ao 80 a cabeça inclina para o lado, a escutar | barra mexe 8; chama tremula |
| `walk-loop` | 34 | 1,10 | passo de 440, liso; cabeça e prato nivelados | barra atrasa 4 quadros; a ponta do sapato aparece |
| `run-loop` | 20 | 0,63 | passo de 640, inclinada 10°; a direita faz concha à volta da chama | véu para trás até 30°; a barra de trás nunca acima de z 700 |
| `attack` | 37 | 1,20 | ver abaixo | |
| `hit` | 16 | 0,50 | fecha-se em volta da vela: ombros para a frente, queixo no peito, meia volta de 25° para proteger a chama | véu dá a volta 3 quadros depois; chama quase apaga (0,3) e volta |
| `alert` | 35 | 1,13 | ver abaixo | |
| `call-loop` | 46 | 1,50 | ver abaixo | |
| `call_end` | 30 | 0,97 | ver abaixo | |
| `death` | 74 | 2,43 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **0,8 m/s** a andar, **2,0 m/s** a correr. Largura nos ciclos 0,70 m (teto 1,1).

### `call-loop` e `call_end`: chama, e o morto descansa
Uma volta do `call-loop` e o `call_end` somam **2,47 s**, o tempo que o chamado tem hoje no jogo.

- **`call-loop`, pose:** braços abertos, palmas para cima, em (±560, -170, 1240), a 82% do alcance; cabeça erguida 8°, peito aberto. O véu sobe nos antebraços e pende em **duas asas de ~600 de altura e 1,25 m de ponta a
  ponta**, com a barra dos lados em z ~640. O vestido escuro aparece inteiro no meio.
- **O que mexe:** as mãos sobem e descem 40 com a respiração; do 12 ao 22 a cabeça avança 6°, um nome; do 34 ao 42, outro. As asas atrasam 5 quadros. A chama cresce até 1,3.
- **Entrada:** mistura de 0,20 s a partir do `idle-loop`. **Interromper:** `hit` com mistura de 0,06 s, em qualquer quadro.
- **`call_end`:** 1–10, a cabeça avança e diz o nome certo; **o lacaio apaga no 10 (0,30 s)**. 8–16, as mãos descem juntas até a cintura e a cabeça baixa 25°; as asas fecham no 20. Segura até o 22. 23–30, levanta os olhos e volta à
  pose do 1 do `idle-loop`.
- **Nada sai dela:** nem luz, nem partícula, nem fio. Quem muda é o lacaio.

### `attack`: empurra e guarda a vela (acerto no 16 = 0,50 s)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–6 | a esquerda puxa o prato para junto da anca, para trás: (230, 40, 1010); o ombro esquerdo recua | |
| 5–12 | a direita recolhe ao ombro, palma para a frente: (-190, -140, 1240); peso no pé de trás | a manga escura sai do véu |
| 13–16 | passo de 280 com o pé direito, o tronco gira 35°; **a palma bate no peito do outro** | direita **(-40, -900, 1330)**, a 90% do alcance |
| 17–19 | segura; a cabeça já vira para a vela | |
| 20–37 | recolhe o pé e a mão; o prato volta ao meio por último | volta à pose do 1 |

Janela de dano 15 a 17; cancelável do 22. É golpe de quem afasta: fraco, sem arma, de corpo inteiro.

### `alert`: ergue a vela para te ver a cara (pose forte no 12 = 0,37 s)
1–5: a cabeça vira de uma vez, os ombros sobem, a direita tapa a chama. 5–12: **a esquerda ergue o prato acima da testa**, (190, -330, 1560), e o véu desse lado abre em asa; a direita fecha-se nas tabuinhas, contra o peito.
Olhos no inimigo por baixo da chama. Segura até o 22; volta até o 35.

### `death`: deita-se no próprio lençol
| Quadros | O que acontece |
|---|---|
| 1–7 | o golpe dobra-a para a frente; as duas mãos no prato |
| 8–26 | recua um passo e desce, joelhos juntos, sem largar a vela; **senta no chão no 26**, sobre o véu |
| 27–36 | pousa o prato no chão à esquerda, a 300 dela, com cuidado (36). A chama continua |
| 37–51 | deita-se devagar: rins no 42, ombros no 47, **a nuca por último no 51** |
| 44–60 | as pernas estendem; os braços abrem para os lados, palmas para cima; o véu abre no chão, por baixo e em volta |
| **54–58** | **a chama apaga-se sozinha** |
| 50–64 | as tabuinhas escorregam para o lado direito do peito e param; a frente da saia assenta entre as pernas |
| 66–74 | tudo parado do 66 em diante |

**Repouso:** de costas, direita, pernas quase juntas, braços abertos, rosto à mostra. Ponto mais alto, o peito, em z até 260 (estimado). A 52°: **lençol claro estendido, 1,25 m de largura, com um corpo escuro ao meio.** Domingos acaba de costas sob
o couro, Catarina em estrela, Sancha torcida; só ela tem o pano claro **por baixo**. Sem sangue, sem pano sobre o rosto. Ocupa 1,6 × 1,25 m.
**Volumes rígidos ao deitar:** nada nas costas. A matraca fica sobre a coxa direita, à vista, e o prato já está no chão.

## 8. Ossos extras e encaixes
**Onze** além dos 52: 63 no total, com uma vaga livre.
- `sec_prato` (filho de `LeftHand`), `sec_chama` (filho de `sec_prato`), `sec_colar` (filho de `Spine2`);
- **véu, quatro**, filhos de `Spine2`: **`sec_veu_T1` e `sec_veu_T2` no meio das costas** (z 1150 e 780, o segundo filho do primeiro); `sec_veu_E` e `sec_veu_D`, a parte que pende de cada braço;
- **saia, quatro**, filhos de `Hips`: `sec_saia_FE` e `FD` sobre as pernas, **`sec_saia_F` no meio da frente** e **`sec_saia_T` no meio das costas**.

**Por que os ossos do meio:** foi ali que a saia da Catarina ficou no ar. Deitada, o meio da frente da saia cai entre as pernas, e o do véu fica plano no chão.
- `sec_veu_E` e `D` seguem a posição do meio do antebraço em 70% e obedecem ao prumo no giro: é o que faz a asa pender em vez de esticar. Giro, posição e escala (0,5 a 1,2).
- **Ordem do cálculo:** saia primeiro, véu depois, com a saia e os braços em `pernas`. O `comum/saia.py` prende ao quadril todo osso sem pai na lista: para o véu, use os painéis presos a `Spine2`, como na capa do Afonso.
- **O canto do véu não pode entrar nas costas ao deitar:** foi o defeito da Guiomar. Do 42 ao 66, nenhum vértice do véu acima da superfície do corpo, por trás.
- **Metas:** perna fora 0 nos ciclos e em repouso, até 25 em trânsito; véu e saia, no fim da `death`, até 30 do chão onde não há corpo por baixo; pano dentro do chão até 10.

**Encaixes para troca:** cabeça e peito (véu, uma peça só), braços, pernas, pés, mão esquerda (prato, vela e chama). A mão direita está vazia: `sec_arma` não existe nela. Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | mãos abertas: mais triângulos na palma |
| Cabelo | `mechas.plantar`, `sobrancelhas` | — |
| Vestido, mangas | `roupa.casca_pano`, `manga`, `costurar` | manga justa |
| Saia | `roupa.Saia`, `malha_saia`, `beirada_virada`; `saia.Saia` | — |
| Pesos da saia | `saia_perna.pesos` como modelo | coluna do meio, a mesma do Soeiro |
| **Véu** | `cabeca_pano.justo` no alto; `panos.lenco` para a abertura do rosto; `avental.folha` para o pano aberto com espessura; `corpo.desfazer` | peça nova: pousa nos braços e abre em asa |
| Cinto, sapatos, gola | `roupa.cinto`, `calcado`; `cabeca_pano.Gola` | — |
| Colar | `avental.assentar`; `pendurado.pendular` para o balanço | nove tabuinhas |
| Prato, vela, chama, matraca | `estudio/props_base.py` | peças novas |
| Queda | `pouso.cabeca`, `deita`, `braco` | — |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | canal de emissão, como no lacaio |

Não servem aqui: avental, touca, lenço de nó, chapéu, rolo de manga.

## 10. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Véu com pregas, abertura, rugas; prato, vela, chama; tabuinhas; matraca | malha | malha simples; 8 pregas; nove tabuinhas de 8 triângulos |
| Listas, vinco do lençol, marcas queimadas, pesponto | cor e relevo | cor |
| Escorrido de cera, lasca do prato, tira do batente | malha rasa | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Véu largo da cabeça aos joelhos, aberto na frente | sino de 0,70 m que vira asa de 1,25; vinco de lençol e listas | mulheres de pano pela cabeça a encomendar as almas |
| Palmas para cima, vela em prato de barro | prato pousado na palma, chama de 18 × 40 | |
| Nove tabuinhas; sobra cordel | seis à direita, três no fundo, esquerda nua | marcas de casa |
| Matraca que não usa | batente atado com tira | matraca de madeira |
| Fica parada enquanto chama | `call-loop` de 46 quadros, interrompível em todos | |

## Orçamento
Cheia: **16 400** de 18 000. Leve: **4 300** de 5 000. Por peça no `design.json`. O que sobrar vai para as pregas do véu nos braços.

## Notas para o Modelador
**Essencial, nesta ordem:** véu com pregas de verdade e borda listada; fenda escura; mãos abertas; asas quando ela chama; chama; colar meio vazio.
**Pode simplificar:** vestido sob o véu, nuca, cinto.
**Não incluir:** halo, transparência, pano no queixo ou no rosto, cruz, terço, livro, caveira, ferro, lágrima, sangue, verde-água, cabelo solto.
**Comece pela prova:** véu liso, sem prega, nas quatro poses da seção 3. Se falhar ali, nada depois conserta.
**T-pose:** o véu fica estendido sobre os braços e o prato nivelado na palma. Véu e sola somam ~1%, dentro dos 5%.
