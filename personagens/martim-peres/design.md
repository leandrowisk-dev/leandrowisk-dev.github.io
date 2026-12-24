# Martim Peres, "o Vara" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Um prego torto."** Cabeça larga de palha, corpo fino e comprido embaixo, um pouco vergado. A roupa foi cortada para um homem mais
gordo: ele mesmo, antes de dar a parte dele. O forcado chega aonde ele não quer que ninguém passe.

## 1. Silhueta e leitura
- **Forma base: prego.** Disco chato mais largo que os ombros; daí para baixo, tudo estreito, com pernas muito compridas à vista.
- **Elemento marcante:** disco de palha de 460 com uma vara que sai de baixo dele e termina em **três dentes abertos**.
- **Proporção:** 1,84 m, ~7,8 cabeças. Ombro de 390, caído; braço e canela finos; pulso e tornozelo sobrando da roupa.
- **Assimetria:** dentes à frente-esquerda, pé do cabo atrás-direita; mordida na aba do chapéu; ponta de cinto pendurada à esquerda;
  barra da túnica descosida atrás, à direita; fita só no pulso esquerdo.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Chapéu, 450 × 470 | 25 × 21 px | 39 × 32 px | clarear a palha, nunca aumentar a aba |
| Três dentes, abertura de 260 | 14 px, cada um com 1 a 1,5 px | 23 px; 2 px | raiz do dente até Ø 30 e madeira mais clara; não juntar os dentes |
| Cabo, da mão ao garfo | ~50 px × 2 px | ~80 px × 3 px | clarear a crista |
| Pernas abaixo da túnica | 26 px de altura | 41 px | subir a barra até z 790 |
| Ponta do cinto | 1 × 7 px | 2 × 12 px | é detalhe de perto; não alargar |

**Valores** (luminância linear; chão 0,03 a 0,05): linho 0,46; palha 0,41; fita 0,37; madeira 0,30; pele 0,29; barro 0,17; burel 0,11;
cabelo 0,06; couro 0,07. Claro em cima, médio no tronco, escuro nas pernas: ele "some" para baixo, e o disco e a vara ficam.

### Por que não se confunde com os quatro já desenhados, nem em cinza
| | Martim | Quem poderia confundir | O que separa |
|---|---|---|---|
| Palha na cabeça | disco **chato de 460, solto**, 25 px, com anel escuro na copa | Constança: aba 336, 19 px, pano claro caindo na nuca | o dela é menor que o quadril dela; o dele é **maior que tudo o que está embaixo** |
| Abaixo da cabeça | tubo estreito, **pernas separadas à vista** desde z 770 | Constança: dois gomos de 540 e saia clara | ele não tem pano abaixo da coxa |
| Ferramenta | vara à frente que **abre em três** | Maria: vara de lado a lado que acaba em disco | a dele aponta para a frente; a dela barra. Ele tem disco em cima, ela embaixo |
| Tronco | médio, estreito, manga comprida | Estêvão: bloco claro largo, machado curto; Domingos: couro escuro largo, braços nus | metade da largura; nenhum braço nu |
| Pose | vergado, joelhos moles, passo aberto para a frente | Maria e Domingos retos ou para trás | tronco 10° à frente, pescoço esticado |

**Lacaio do Ermo** (disco de junco): o dele é cinza e fica nos ombros, com crânio em cima; este é amarelo, na cabeça, com túnica embaixo.

## 2. Corpo
- 40 anos, magro de comer pouco, não doente: clavícula, tendão do pescoço, nó do cotovelo e do pulso à vista; mão grande para o braço.
- **Estica e afina de verdade.** Com os valores do grupo, os corpos prontos saíram mais cheios e atléticos que o design. Por isso os alvos de tronco,
  braço, perna e pescoço já vêm fortes no `design.json`. Meta no corpo pronto, em T-pose: ombro a ombro 390 a 410; cintura 270 a 285 de largura;
  coxa até Ø 150; canela até Ø 100; antebraço até Ø 75.
- **Rosto simples, o do pai:** comprido, bochecha funda, nariz longo de ponta caída, olho cinza de pálpebra pesada, orelha grande. Barba de quatro
  dias só na cor, mais grisalha no queixo. Assimetrias: nariz 2 para a esquerda, ruga mais funda na bochecha direita.
- **Cabelo** castanho-acinzentado, liso, até a nuca, achatado pelo chapéu, com marca de aperto. **Existe inteiro**: o chapéu cai na morte.
- **Pele** queimada do nariz para baixo e nas mãos; testa mais clara, onde o chapéu cobre. Rugosidade 0,55 a 0,65.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Camisa de linho** | 1,5 / 4 | gola frouxa que sobra 16 acima da túnica; punho de 28 à vista, puído | cordão na gola |
| 2 | **Calça de burel** | 2,5 / 4; joelho 14 | justa e **curta demais**: acaba em z 190; joelheira de pano cedido, três rugas atrás do joelho; duas na virilha | amarrada na cintura, escondida |
| 3 | **Sapatos** | sola 5, corpo 2,5 / 5 | baixos, cano de 80, bico redondo; entre eles e a calça, **100 de tornozelo nu** | tira com nó por fora |
| 4 | **Túnica curta** | 3 / 25 no peito | ver abaixo | cinto |
| 5 | **Cinto fino** | 18 × 3 | argola de madeira Ø 30 com pino; furo novo feito a faca; **ponta de 260 sobrando**, que cai à esquerda; marca clara no furo velho | ele mesmo |
| 6 | **Fita da Aldonça** | 16 × 1 | duas voltas no pulso esquerdo, por cima do punho da camisa; nó e duas pontas de 90 e 70 | nó |
| 7 | **Chapéu de palha** | 4 | ver abaixo | assenta na cabeça, sem amarra |

### A túnica que sobra (a peça principal)
- **Costura do ombro caída:** passa 45 do ombro e desce pelo braço, com uma ruga que vai dela à axila. É isso que afina o ombro de verdade.
- **Cintura:** o cinto junta pano para 330 numa cintura de 280. Nascem **12 pregas fundas** (18 a 26), mais juntas na frente e atrás. Acima do cinto o
  pano faz um **papo** que cai 45 por cima dele, com dobra no fundo e sombra. Dos lados do papo vê-se o cinto; no meio, ele some.
- **Barra** em z 770, 430 de largura, com beirada virada de 12. As pregas do cinto abrem e morrem antes da barra.
- **Fenda na frente**, de z 890 até a barra: a aba direita passa 30 por cima da esquerda. Parado, não se vê a calça. Cada perna leva a sua aba.
- **Barra descosida:** atrás, à direita, num trecho de 170, a beirada desceu 14 e ondula. A Aldonça já não costura. É a única marca de descuido:
  **ele não tem remendo**, para não repetir o pai.
- **Manga** folgada (20), **curta para o braço**: acaba 95 antes do punho, com quatro rugas do cotovelo para baixo. Nenhum dos quatro prontos tem
  manga comprida.
- Lisa no peito e nas costas. O foco é a cintura.

### O chapéu
- Copa oval de 186 × 212 por fora (178 × 204 por dentro), altura **95**, alto amassado. Aba de 130: 450 × 470. Fita de burel de 22 em volta da copa.
- Aba mole: cai 7° na frente, 14° atrás e à direita, com onda de 9. **Mordida** de 60 × 24 na borda, à frente-direita, com fiapos: foi um boi.
- Tombado 6° para trás, para o rosto aparecer de frente. Trança de 12 em espiral, com sombra entre as voltas.
- Altura: aba em z ~1765 e topo em ~1865, dentro da tolerância do inspetor (até 1932).

### Gola: não repetir a fresta
Usar `cabeca_pano.Gola`, com fundo de 45 e a pele escondida recuada 6. Aqui a gola é **frouxa** e o pescoço, fino e comprido: o fundo precisa entrar
até 40, não 30. Os pesos da borda de dentro são os da pele que ela toca. **Teste** na cheia, na leve e no `_mixamo.fbx`: cabeça a 40° para cada lado, 25°
para baixo e 20° para cima. Sem fundo à vista, sem pele no linho, e a aba do chapéu a 20 ou mais das costas.

## 4. Forcado
**Um galho só**, de 1700, ~1,0 kg (calculado). `s` = distância a partir do pé do cabo. **Equilíbrio em s ≈ 840.**
| Parte | Medida |
|---|---|
| **Cabo** | s 0 a 1360; oval de 35 × 32, 30 × 30 perto da forquilha; curva natural de 14 e dois nós de galho cortado, 3 salientes; pé arredondado |
| **Forquilha** | s 1360 a 1430: o galho **incha** até 48 × 34 e se divide em três, com o veio abrindo junto; vinco escuro em cada axila |
| **Dentes** | 320 cada; raiz Ø 26, ponta romba Ø 13; o do meio segue o cabo; os de fora saem em curva, abrem até 130 do eixo e ficam quase paralelos |
| **Curva** | os três sobem juntos 65, como dedos de mão aberta. O dente direito é 12 mais curto |
| **Uso** | pontas endurecidas no fogo, escuras nos 50 finais; pega lisa; casca só num trecho de 40, junto à axila esquerda |

**Mãos** (centro da palma, a partir do pé): parado, direita **440** e esquerda **893**; andar e correr, 440 e 880; golpe, direita 180 e esquerda de 620 a
400. A direita é a de `sec_arma` e corre no cabo; a esquerda é o apoio da alavanca.

**Não vira tridente:** nada de ferro, sem travessa, dente curvo e desigual, ponta romba.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `barro` | #8F6B47 | dominante: túnica | terra ruim |
| `palha` | #CBA75C | secundária: chapéu | centeio |
| `burel` | #625B51 | calça; fita do chapéu | |
| `linho` | #C0B394 | gola e punhos | |
| `madeira` | #B08F5E | forcado, argola do cinto | |
| `couro` | #6A4429 | cinto, sapatos | |
| `fita` | #C79A83 | acento: fita de cabelo | Aldonça |
| `pele` | #B88768 | corpo | |
| `cabelo` | #54483B | cabelo, sobrancelha | |
| `olhos` | #6B665C | olhos | os do pai |

O grupo previa barro #9A6A3F e burel #6F675C. Puxei o barro para o cinza porque ele encostava na côdea da Maria (#A8703F), e escureci o burel para a
perna separar da túnica.

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã da túnica | #8F6B47 | #A27E58 | #573E28 | 0,96 | 0 | sarja de 1,8; ombros desbotados #9E805E, sem costas gastas; avesso #4C3724; beirada com pesponto cru | `pano`, com `caban` |
| Papo e pregas da cintura | #8F6B47 | #A27E58 | **#48321F** | 0,96 | 0 | o fundo do papo é a cor mais escura da roupa | `pano` |
| Burel da calça | #625B51 | #766E62 | #39342D | 0,95 | 0 | trama aberta; joelho liso e claro #7B7265, 0,88; poeira nos 60 da barra | `la_aberta` |
| Linho | #C0B394 | #CFC4A8 | #8E8267 | 0,92 | 0 | fio de 1,3; punho puído e encardido | `linho`, com `hessian_230` |
| Palha | #CBA75C | #D8B870 | #7E6230 | 0,74; crista 0,60 | 0 | trança em espiral no relevo; velha: manchas #B08E50 na copa; ponta solta na mordida | `palha`, a mesma da Constança |
| Cabo do forcado | #B08F5E | #C6A775 | #785B37 | 0,76; pega **0,44** | 0 | veio ao longo; plaina rasa; pega #87673F em s 120 a 1000 | `madeira` |
| Forquilha e dentes | #BC9D6C | #D0B384 | #6E5232 | 0,70; lado de cima **0,40** | 0 | veio que abre em três; polido de feno por cima | `madeira`, veio guiado, **novo** |
| Pontas no fogo | #4A3524 | #6B4E35 | #2C1F16 | 0,82 | 0 | passagem de 30 para a madeira clara | por código, a da pá da Maria |
| Couro | #6A4429 | #8E6540 | #3C2415 | 0,60; quina 0,42 | 0 | vinco no furo velho; ponta do cinto mais nova #7A5234 | `couro`, com `fabric_leather_02` |
| Fita | #C79A83 | #DDB6A0 | #96695A | **0,48** | 0 | tecido fino de seda gasta, trama de 0,5; borda firme; o único pano que brilha | por código, **novo** |
| Pele | #B88768 | #C99C80 | #99604A | 0,60 | 0 | poro; tendão; barba de quatro dias #6A5D50 a 45% | `pele_base`, `mao`, `rosto` |
| Cabelo | #54483B | #7B6E60 | #2E261E | 0,68 | 0 | liso, um fio em sete cinza; anel marcado do chapéu | `cabelo` |

**Sem metal**, como a Maria. O que separa os materiais: palha seca, lã fosca, madeira polida, couro e seda. No render, a fita não pode virar rosa vivo.

## 6. Pose parada
Pés a 340 de lado, o esquerdo 150 à frente, joelhos a 14°. Tronco 10° à frente e virado 15° para a direita; ombros caídos; **pescoço esticado**, queixo
nivelado, olhando por baixo da aba. O forcado sai de trás da anca direita, cruza na frente da barriga e desce para a frente-esquerda.

| Ponto | Posição | Conta |
|---|---|---|
| Palma direita (s 440) | (-285, -60, 1090) | a ~340 do ombro: cotovelo para trás e para fora |
| Palma esquerda (s 893) | (-40, -420, 965) | a ~565 do ombro; **alcance estimado de 640** |
| Pé do cabo (s 0) | (-523, 290, 1211) | passa 55 ou mais por fora do cotovelo direito |
| Forquilha (s 1380) | (224, -807, 831) | |
| Ponta do dente do meio (s 1700) | (397, -1062, 742) | curva para cima |

Ocupa **1,05 m** de lado e 1,45 de fundo. A Maria mostrou que o braço pronto alcança menos que o estimado: se a esquerda não chegar, traga-a até s 840 e
mantenha a direção (0,54; -0,80; -0,28).

## 7. Ações
30 quadros por segundo. Largura total em `walk-loop` e `run-loop`: **até 1,1 m**.
| Ação | Quadros | Corpo | O forcado |
|---|---|---|---|
| `idle-loop` | 112 | verga e desverga devagar, como vara no vento; no ~60 olha para trás, para a porta | os dentes sobem e descem 25, três quadros atrasados |
| `walk-loop` | 36 | passo comprido e mole, joelho sempre dobrado, a cabeça não sobe nem desce mais que 15; ponta do cinto e fita atrasam | aponta mais para a frente: palmas (-280, -20, 1060) e (-82, -398, 954). Largura **0,90 m**. Dente nunca abaixo de z 600 |
| `run-loop` | 24 | passada larga, tronco 16° à frente; a aba bate | nivelado: palmas (-285, -10, 1060) e (-100, -406, 1016); dentes em z ~930. Largura **0,85 m** |
| `attack` | 54 | ver abaixo | |
| `hit` | 16 | verga para trás na altura do peito, um pé recua; a cabeça chega depois e o chapéu tomba 8° | o cabo sobe na frente e apara |
| `alert` | 76 | fala com os bois quando tem medo: estala a língua e **ergue a aba** com o dedo (24–38); olha longe (38–50); dá meio passo de lado, para tapar a porta (52–62); volta | os dentes pousam no chão (16–22) enquanto a esquerda larga; sobem em 50–58 |
| `death` | 80 | ver abaixo | |

> **O que vale agora:** o golpe de feno abaixo virou `work-loop`; `attack` e `alert` são de combate e foram refeitos. Tempos e quadros finais em `animacao.md`.

### `attack`: espeta baixo, ergue de lado
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–9 | recua o peso, tronco abre 30° para a direita; a direita corre de s 440 para 180; os dentes baixam | direita (-300, 170, 1080); esquerda (-212, -226, 910), s 620; dentes a 1,20 m, z ~490 |
| 10–11 | segura | |
| 12–14 | passo de 420 com o pé esquerdo; tronco 22° à frente; **espeta reto e baixo**. Acerto no **14** | direita (-100, -656, 1002); esquerda (-78, -850, 900), s 400; dentes a **~2,0 m, z ~300** |
| 15–17 | os dentes entram por baixo; a mão esquerda para e vira apoio | |
| 18–26 | **ergue de lado:** desce a direita, abre o tronco 45° para a direita, joelhos esticam; os dentes sobem num arco largo | direita (-120, -330, 960); esquerda (-330, -465, 1125), s 480; dentes em **(-1185, -1015, 1795)** |
| 27–31 | gira o cabo 110° sobre si mesmo: despeja, como feno no carro | |
| 32–54 | desce os dentes pela frente, baixos, até a esquerda; recolhe o pé; a direita volta a s 440 | desacelera; os 6 últimos quadros quase parados |

Dano de 13 a 14; de 16 a 26 o outro sobe e é jogado para a direita dele. Cancelável do 42. Os dentes andam ~0,8 m na estocada e **mais de 2,2 m** no arco: é o
arco que se lê a 52°. A Maria varre baixo, na horizontal, para a esquerda; ele **sobe**, para a direita. O cabo fica sempre do lado direito do corpo: nunca
passa na frente do rosto nem por cima do chapéu.

### `death`: dobra-se, e não cabe na dobra
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe o verga para o lado; os dentes caem no chão no 8 e ele se apoia no cabo inclinado |
| 9–22 | as mãos escorregam pelo cabo, devagar; joelho esquerdo no 17, direito no 22, com peso: a túnica sobe e assenta |
| 23–31 | o cabo foge da mão para a direita dele, bate no 29 e para no 35; a cabeça pende e **o chapéu cai** (25), bate de borda no 31 |
| 26–42 | o chapéu bambeia como moeda e deita, à frente-direita, a 350 ou mais da cabeça |
| 28–44 | senta nos calcanhares; o tronco desce sobre as coxas em duas paradas; o antebraço esquerdo chega ao chão no 37, a testa pousa nele no 44 |
| 45–49 | a dobra aguenta um instante: parece que acabou |
| 50–61 | o ombro esquerdo cede e ele **tomba para a esquerda**, longe do forcado: quadril no chão no 56, ombro no 58, a cabeça sobre o braço esquerdo no 61 |
| 58–69 | as canelas escorregam para trás, compridas demais para a dobra: joelhos de ~140° para **~85°**; o braço direito cai à frente do peito (64) |
| 70–80 | as pontas da fita assentam por último (71), à frente do rosto; **tudo parado** do 73 em diante |

**Repouso:** deitado sobre o lado esquerdo, encolhido, coxas a ~75° do tronco. Ponto mais alto, ombro ou anca direita, em z **até 420** (estimado). O braço
esquerdo fica estendido para a frente, com a fita à vista. A 52° lê-se um corpo em vírgula: dorso cor de barro, pernas dobradas, cabeça de cabelo escuro e
um disco de palha **solto, longe dela**, que é o sinal mais rápido de que acabou.

Sem sangue. Estêvão também acaba de lado, mas esticado (1,49 × 0,63); Martim é uma vírgula. Ocupa ~1,2 × 0,9 m; com o forcado, até 2,0 × 1,6.

## 8. Ossos extras e encaixes
**Sete** além dos 52 (teto: 8):
- `sec_arma` (mão direita); `sec_chapeu` (filho de `Head`, centro da copa); `sec_fita` (filho de `LeftForeArm`, no nó);
- `sec_tunica_FE`, `sec_tunica_FD`, `sec_tunica_TE`, `sec_tunica_TD`: frente e trás de **cada perna**, pivô em z 960, até a barra.

**Por que a túnica não vira tubo nem fura na `death`:**
- No Estêvão, um painel só da frente servia às duas coxas. Aqui cada coxa tem o seu, na frente e atrás, e a fenda separa as abas de verdade.
- Os nomes acabam em E e D: `comum/saia.py` já entende como lado de cada perna. Usar os quatro em `cima` e nada em `baixo`: assim **os quatro são
  pontas** e aceitam giro, posição e escala (0,4 a 1,3).
- Pesos: até z 1000 é quadril; daí à barra, passa para o painel do seu quadrante, com mistura de 80 no meio da frente, das costas e dos lados. A frente
  acompanha a coxa em ~75%, como no Estêvão. O papo e o cinto são 100% quadril e `Spine`.
- Enquanto ele se dobra (28 a 49), as costas da túnica **sobem** com o tronco: a barra de trás para sobre as nádegas, sem entrar na calça.
- No tombo, os dois painéis da direita (`FD`, `TD`) escorrem por cima da coxa e pousam; os da esquerda (`FE`, `TE`) ficam presos por baixo, até 10 dentro do
  chão. A barra já não anda no 73. Limites: perna fora do pano 0 em repouso e até 25 em trânsito.
- A ponta do cinto usa os pesos da aba esquerda; não tem osso.

**Encaixes para troca:** cabeça (chapéu; o cabelo é inteiro), peito (túnica e cinto), braços, pernas, pés, arma. Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` ou dos prontos | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto dele; **tornozelo nu**: anel de pele de z 85 a 200 |
| Cabelo | `mechas.calota`, `plantar`, `sobrancelhas` | cabeça inteira coberta, com anel do chapéu |
| Gola | `cabeca_pano.Gola` | mais frouxa; fundo até 40 |
| Túnica, corpo e mangas | `roupa.casca_pano`, `manga`, `costurar` | ombro caído 45, **papo sobre o cinto**, manga comprida |
| Túnica, barra | `roupa.Saia`, `malha_saia`, `beirada_virada` | fenda com abas sobrepostas; barra descosida; pesos por quadrante |
| Calça | `roupa.calca` | mais justa, curta, joelheira |
| Cinto | `roupa.cinto`; `avental.correia` e `assentar` para a ponta comprida | argola de madeira com pino |
| **Chapéu** | a construção de `constanca-gil/props.py` (`_aba`, `_copa`, espiral por UV), passada a parâmetros | medidas, copa mais alta, fita, mordida; sem cordão |
| **Fita** | `avental.fita_pano` e `no_pano`, feitas para o lenço e o laço da Maria | duas voltas no pulso, seda |
| Sapatos | `roupa.calcado`, `no` | cano 80 |
| **Forcado** | `estudio/props_base.py`; mesmo osso e eixos da pá da Maria | peça nova: forquilha tripla sem emenda |
| Pano na morte | `comum/saia.py` | configuração de um nível só |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, touca, rolo de manga.

## 10. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Papo e 12 pregas, fenda, ponta do cinto, aba mole com mordida, forquilha e curva dos dentes, tornozelo | malha | malha simples; 8 pregas |
| Barra descosida, rugas da manga e da calça, nó da fita, fita do chapéu | malha | relevo e cor |
| Trança da palha, pesponto, joelheira gasta, furo velho do cinto, nós do galho | relevo e cor | cor |
| Pontas queimadas, veio, barba de quatro dias | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Comprido, ombros caídos, joelhos meio dobrados | prego torto: 1,84 m, costura do ombro 45 abaixo, joelhos a 14° | baralho de formas: só ele é mais largo na cabeça |
| Chapéu largo, túnica que sobra | aba de 130; papo sobre o cinto, furo novo, ponta de 260 | túnica cintada até o joelho ou mais curta, de trabalhador |
| Fita da Aldonça | duas voltas no pulso esquerdo, o único pano com brilho | tecidos estreitos de seda, Londres, séc. XIV |
| Espeta baixo, ergue de lado | estocada a z 300 e arco de 2,2 m para a direita e para cima | forcado de uma peça só, de virar palha |

## Orçamento
Cheia: **17 550** de 18 000. Leve: **4 640** de 5 000. Por peça no `design.json`. O que sobrar vai para as pregas da cintura.

## Notas para o Modelador
**Essencial, nesta ordem:** corpo fino de verdade; chapéu largo e mole; papo da túnica sobre o cinto; pernas compridas com tornozelo nu; forquilha
que nasce do galho; ombro caído.
**Pode simplificar:** camisa (só gola e punhos), alto da cabeça sob o chapéu na leve.
**Não incluir:** remendo, bolsa, capuz, faca, fivela de ferro, dentes de ferro, travessa no forcado, músculo marcado, palha solta na roupa.
**Corpo:** confira magreza **antes** de vestir. Se sair cheio, some os alvos `-decr` de tronco, braço e perna até 1,0 e só depois baixe `weight` até 0,10.
**T-pose:** o forcado fica deitado ao longo de Y, na altura da mão, com a curva dos dentes para cima: não muda a altura medida.

## Histórico de correções
- **2026-12-23, pedido do Diretor:** a `death` terminava de joelhos, dobrado, e visto de cima parecia vivo. Agora a dobra cede e ele tomba para a esquerda,
  encolhido, em até 420 de altura; de 78 para 80 quadros. Mudaram as seções 7 e 8 e, no `design.json`, `acoes.death` e o `porque` de `sec_tunica_TE`.
- O código do chapéu passa, com parâmetros, de `constanca-gil/props.py` para `camponeses/comum/` (Props).
