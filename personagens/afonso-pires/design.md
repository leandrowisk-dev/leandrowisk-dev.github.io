# Afonso Pires, "o Pedrisco" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Um homem pequeno na capa do irmão."** A capa arrasta, o capuz sobra, e por baixo há um corpo rijo pronto a correr. Entre as mãos dele, frouxa como
corda de estender, a funda carregada. No cinto, o chocalho mudo.

## 1. Silhueta e leitura
- **Forma base: gota inclinada.** Capuz pequeno em cima, capa que abre até a panturrilha, tudo a pender para a frente. Pernas finas e listradas embaixo.
- **Elemento marcante:** gota de burel claro com **rosto à vista**, bolsa cheia que salta à esquerda e a curva clara da funda à frente.
- **Proporção:** 1,58 m, ~7,2 cabeças: proporção de **adulto**. Na pose, ~1,50 m.
- **Assimetria:** capa jogada para trás do ombro direito; bolsa à esquerda; funda descendo da direita para a esquerda; chocalho à esquerda do meio.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Capa, do ombro à barra | 38 × 34 px | 59 × 53 px | |
| Capuz com o rosto | 13 px; rosto 6 × 5 px | 20 px; 9 × 8 px | recuar a borda do capuz mais 15 |
| Bolsa | 12 × 10 px | 19 × 16 px | afastar 20 do corpo |
| Funda, em U | ~25 px, 1 px de espessura | ~40 px | clarear a lã; tira até 14 de largura |
| Faixas das pernas | 2 × 12 px cada, claras | 4 × 19 px | |
| Volta da funda no golpe | círculo de ~78 px | ~120 px | é o movimento que se lê, não a corda |

**Valores** (luminância linear; chão 0,03 a 0,05): lã da funda 0,51; linho 0,38; faixas 0,28; pele 0,25; pedra 0,25; burel **0,21**, crista 0,32; couro 0,11;
calça 0,08; cabelo 0,03.

### Não é o Venâncio
| | Afonso | Venâncio |
|---|---|---|
| Capuz | recuado: **testa, franja e rosto à luz**; bico mole de 60 caído para trás | fechado, redondo, rosto na sombra, olhos acesos |
| Forro | #5E5243, castanho | preto |
| Capa | burel **quente**, uma peça do ombro à panturrilha, aberta na frente | capa curta cinza-fria sobre saia preta até o chão |
| Pernas | duas, finas, listradas de claro | nenhuma |
| Altura e postura | 1,50 na pose, na ponta dos pés | 1,72, lento, com cajado mais alto que ele |
| Perigo | nenhum brilho, nenhum osso | verde aceso |

### Não é uma criança
Cabeça de tamanho certo (nunca aumentar), ombro mais largo que o quadril, **maxilar e pomo de adão marcados**, barba rala de homem novo no queixo e no buço, mão grande
de veia saltada, pele curtida com pé de galinha de sol. É a capa que é grande; ele não é pequeno **dentro** da proporção.

### Por que não se confunde com os nove já desenhados, nem em cinza
| | Afonso | Quem poderia confundir | O que separa |
|---|---|---|---|
| Lacaio | gota única, com cabeça da mesma cor | disco largo de junco com crânio claro em cima | sem disco, sem haste; rosto e bolsa |
| Pero | capa média até a panturrilha, capuz | lombo claro deitado, touca clara | Afonso inclina 18°, Pero 46°; valor 0,21 contra 0,40 |
| Guiomar | gota com pernas | sino escuro até o chão | pernas claras, sem véu, sem roda |
| Catarina | castanho médio também | X mostarda, barra escura | nenhum acento de cor nele; capuz |
| Martim | sem aba, baixo | disco de palha, comprido | cabeça e altura |

## 2. Corpo
- 25 anos, seco e rijo: ombro estreito mas quadrado, costela, coxa e panturrilha de subir monte, pouca gordura.
- **Rosto simples:** estreito, maçã alta, nariz curto e direito, boca que já ia falar, olhos castanhos muito abertos. Barba rala, só pelo curto e cor. Assimetrias:
  sobrancelha esquerda cortada por cicatriz velha de 12, canto da boca à direita mais alto, uma narina mais aberta.
- **Cabelo** castanho-escuro, cortado à faca, 60 a 90: franja à mostra. **Cabeça coberta por inteiro**: na `death` o capuz cai e ela aparece.
- **Pele** queimada de sol e vento: nariz e maçãs mais vermelhos, testa mais clara. Rugosidade 0,60 a 0,68.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Calça** | 2,5 / 6 | lã escura, sobra no joelho | cordão escondido |
| 2 | **Faixas de perna** | 2,5 | tira de 45, sete voltas do tornozelo até abaixo do joelho, 12 de sobreposição; uma volta frouxa na direita | ponta enfiada |
| 3 | **Sapatos** | sola 5, corpo 2,5 / 5 | cano 60, moles, sola gasta na ponta | tira dada por cima da faixa |
| 4 | **Camisa** | 2 / 12 | linho grosso até meia coxa, manga até o punho, dobrada uma vez | cordão na gola |
| 5 | **Cinto** | 26 × 3 | couro, z 950. À esquerda do meio, o **chocalho**; atrás, à direita, a **faca** na bainha | nó |
| 6 | **Capa com capuz** | 4 / ver abaixo | a peça principal | botão de couro trançado no pescoço |
| 7 | **Bolsa de pedras** | 3 | 240 × 200 × 110, boca aberta, quatro pedras à vista; correia de 38 do ombro direito à anca esquerda, **por cima da capa** | a correia |

### A capa do Vicente (a peça principal)
- Burel grosso, feita para um homem um palmo mais alto. **Barra em z 300 atrás e 340 na frente**, 720 de largura; ombro da capa cai 45 abaixo do ombro dele.
- **Sem mangas, com duas fendas** de z 1130 a 780 por onde saem os braços. É o que deixa girar a funda sem levantar a capa. Sobre o ombro, uma pala de 70.
- **Aberta na frente.** A aba esquerda cai direita; a **direita vai jogada para trás do ombro** e presa sob a correia da bolsa: mostra camisa, cinto e chocalho.
- Oito dobras largas que nascem no pescoço e no ombro. Beirada virada de 16. Na barra, marca de uma bainha que alguém subiu e que se soltou de um lado, 30 mais
  baixa: tentou encurtá-la e não acabou.
- Um remendo de 140 × 110 nas costas, à esquerda, em baixo.

### O capuz
- Da mesma peça. Folga de 25 no alto, 18 dos lados; **abertura na linha do cabelo**, 35 atrás da testa. Bico curto, mole, de 60, tombado para trás.
- Na nuca, 40 de pano a mais em duas rugas: é o que cede quando a cabeça vira.
- Osso próprio (`sec_capuz`), para cair na `death`.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, de linho: fundo de 45, entra até 30, pele recuada 6, pesos da pele. Aqui o vão que assusta é outro, entre capuz e pescoço: forro do capuz fechado até a gola
(`comum/avesso.py`). **Teste:** cabeça a 40° para cada lado e 25° para cima e para baixo, com o capuz posto **e caído**.

## 4. Funda, pedra, bolsa e chocalho
### Funda de lã trançada
| Parte | Medida |
|---|---|
| **Cordas** | duas, trança chata de **12 × 5**, 640 cada; lã crua com um fio castanho |
| **Dedeira** | laço de 34 na corda que **fica** na mão, no dedo médio |
| **Nó de largar** | nó Ø 13 na ponta da outra, preso entre polegar e indicador |
| **Malhete** | losango trançado de **120 × 70**, fundo de 18, com a pedra dentro |
| **Da mão ao centro da pedra** | **690** |

### Pedra
Seixo de granito, 52 × 46 × 38, ~120 g (calculado). A mesma malha serve à do malhete, às quatro da bolsa e ao **projétil avulso**.

### Os ossos da funda
| Osso | Pai | Pivô, a partir da mão | O que leva |
|---|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | 0 | metade de cima das duas cordas |
| `sec_funda_2` | `sec_arma` | 320 | metade de baixo da corda **presa** |
| `sec_funda_malha` | `sec_funda_2` | 630 | malhete |
| `sec_funda_solta1` | `sec_funda_malha` | 120 do outro lado do malhete | metade de baixo da corda **de largar** |
| `sec_funda_solta2` | `sec_funda_solta1` | 320 | ponta da corda de largar, com o nó |
| `sec_pedra` | `sec_funda_malha` | centro da pedra | a pedra |

- **Antes de largar,** a corda solta volta à mão: `sec_funda_solta2` acaba na palma. Trave a ponta por posição, não por pai. **Depois,** a funda fica uma linha só, de
  1,4 m, pendurada pela dedeira.
- A metade de cima da corda de largar usa os pesos de `sec_funda_solta2`, não os de `sec_arma`: senão ela não sai da mão.
- Cordas de comprimento fixo. Quatro elos retos: a curva vem de pesos misturados em 80 de cada junta.

### A pedra some e reaparece, sem física
- **Quadro de saída: 20.** Até o 19, `sec_pedra` tem escala 1; no 20, **0,001** (não zero, para o motor não perder a normal), em degrau. No mesmo quadro o jogo cria o projétil.
- **Ponto:** a posição do osso `sec_pedra` no 20, que continua válida com a escala mínima: **(-915, -450, 1700)** a partir da raiz, com ele virado para -Y.
- **Direção:** do ponto ao alvo. Sem alvo, (0; -1; 0), nivelada. O ponto fica 0,9 m à direita do corpo: não atire paralelo ao eixo dele, mire.
- **Volta:** a mão esquerda entra na bolsa no 34, sai **fechada** no 38 e cobre o malhete no 45. Só aí, tapada pelos dedos, a pedra volta a escala 1. A mão nunca mostra que
  está vazia.
- Entregar `pedra.glb` à parte: origem no centro, 120 triângulos, atlas de 128. Velocidade sugerida: 25 m/s, sem arco até 8 m.

### Chocalho
Chapa de ferro dobrada, 60 × 50 × 34, boca oval, asa de 16, rebites dos lados. **Entupido de lã crua**, que sai 14 pela boca. Atado curto ao cinto com duas voltas de couro: **não
balança**, por isso não tem osso. É o contrário do que se espera de um chocalho, e é o que ele quer.

### Faca
Cabo de 95 e bainha de 130 de couro, atrás, à direita. **Nunca sai**: a lâmina não é modelada.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `burel` | #8B7B65 | dominante: capa e capuz | o irmão |
| `terra` | #5A5044 | calça | |
| `linho` | #B3A488 | camisa; faixas em `linho__faixa` | |
| `la` | #C9BC9C | acento claro: funda, lã do chocalho | o rebanho |
| `couro` | #7A5334 | bolsa, correia, cinto, sapatos, bainha | |
| `ferro` | #6B6560 | chocalho | |
| `pedra` | #8C8A86 | pedras | |
| `pele` | #B07F60 | corpo | a mais queimada do grupo |
| `cabelo` | #3B2A1E | cabelo, barba, sobrancelha | |
| `olhos` | #4F4030 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Burel da capa | #8B7B65 | #A8967C | #4E4436 | 0,96 | 0 | sarja grossa de 2,2, pisoada; ombro desbotado #998A73; poeira nos 80 da barra; avesso #5E5243 | `pano`, com `caban` |
| Remendo da capa | #6E604D | #857560 | #3E3529 | 0,95 | 0 | lã mais grossa, ponto cru | `la_aberta`, `cruz` |
| Lã da calça | #5A5044 | #71654F | #322C25 | 0,95 | 0 | trama aberta; joelho liso | `la_aberta` |
| Linho da camisa | #B3A488 | #C5B79C | #7C7059 | 0,92 | 0 | fio de 1,5; suor no peito | `linho`, com `hessian_230` |
| Faixas | #9C8F76 | #B2A58B | #655B49 | 0,94 | 0 | ourela em relevo de 2; respingos de terra embaixo | `linho` |
| Lã da funda | #C9BC9C | #DBCFB2 | #887B5E | 0,88; pega 0,70 | 0 | **trança de três** de 12, em relevo; um fio #7A6146; malhete escurecido | `la_aberta` com trança, **novo** |
| Couro da bolsa | #7A5334 | #9A6F49 | #452C19 | 0,62; boca 0,40 | 0 | amolgado pelas pedras; quina clara | `couro`, com `fabric_leather_02` |
| Ferro do chocalho | #6B6560 | #8D8780 | #3A3531 | 0,58 | 0,85 | martelado raso; ferrugem #6B4A36 nos rebites | `metal(martelo)` |
| Granito | #8C8A86 | #A9A7A2 | #5F5D5A | 0,82 | 0 | grão de 2, pintas claras e escuras | por código, **novo** |
| Pele | #B07F60 | #C49474 | #8A5A44 | 0,64 | 0 | sol: nariz e maçã #A5654C; testa #BD8F70; barba rala #4A3A2C a 35% | `pele_base`, `mao`, `rosto` |
| Cabelo | #3B2A1E | #5C4531 | #1F1510 | 0,74 | 0 | mechas curtas, secas | `cabelo` |

Cinco materiais que se separam sem cor: burel pisoado, linho, couro amolgado, granito, ferro. Se a capa virar um bloco liso no render, aprofunde as oito dobras na cor; não
suje.

## 6. Pose parada
Pronto a correr, **não agachado em guarda**: pé esquerdo 260 à frente, **calcanhares 18 no ar**, joelhos a 26°, tronco 18° à frente, pescoço erguido, olhos longe. A direita segura as
cordas ao lado do corpo; a esquerda leva o malhete com a pedra à frente do peito. Entre as duas, a funda pende em **U**.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros, na pose | (±160, -93, 1198) | calculado |
| Palma direita (dedeira) | (-300, -260, 960) | a ~322 do ombro: cotovelo aberto, para trás |
| Palma esquerda (malhete) | (120, -430, 930) | a ~432 do ombro: 80% do alcance de 539 |
| Fundo do U | (-90, -345, ~700) | 100 ou mais das coxas |
| Barra da capa | z ~255 atrás, ~290 na frente | nunca no chão |

Ocupa 0,75 m de lado e 0,85 de fundo. O limite de 20° de joelho do grupo sobe para 26 só nele: é âncora do roteiro.

## 7. Ações
30 quadros por segundo. Largura em `walk-loop` e `run-loop`: ~0,75 m (teto 1,1).
| Ação | Quadros | Corpo | A funda |
|---|---|---|---|
| `idle-loop` | 84 | troca o peso de uma ponta de pé à outra; a cabeça salta de um ponto a outro, como quem conta, e a boca mexe | a esquerda sopesa a pedra duas vezes; o U balança 20 |
| `walk-loop` | 28 | passo leve de 560, meio curvado, a olhar para o chão e para longe | como parada |
| `run-loop` | 18 | **corre agachado:** ver abaixo | esquerda ao peito com o malhete; cordas recolhidas numa volta na mão direita |
| `attack` | 54 | ver abaixo | |
| `hit` | 16 | encolhe-se dentro da capa, ombro direito à frente; salta 120 para trás e cai na ponta dos pés | o malhete não sai da mão |
| `alert` | 72 | leva a mão direita ao chocalho e **aperta-o** (8–22), mesmo mudo; deita a cabeça; ergue-se 60 para ver longe (28–44); assobia sem som e aponta com o queixo para a esquerda, onde está a Sancha (48–58) | esquerda segura o malhete |
| `death` | 72 | ver abaixo | |

### `attack`: uma volta só, por cima da cabeça
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–5 | a esquerda larga o malhete, que cai em arco pela frente das pernas, por fora, para a direita; a direita abre | direita (-420, -150, 1000) |
| 6–10 | endireita-se; a mão sobe pela direita; a pedra passa por trás, baixa, e sobe | direita (-330, 120, 1500) |
| 11–19 | **uma volta inteira**, anti-horária vista de cima, a acelerar: 25° no primeiro quadro, 55° no último. A mão faz um círculo de só 60 | direita ~(-210, -40, 1690) |
| 18–20 | passo de 320 com o pé esquerdo, tronco gira 30° para a esquerda, o braço chicoteia para a frente. **Larga no 20** | direita (-260, -520, 1500); pedra **(-915, -450, 1700)** |
| 21–29 | o malhete vazio salta para a frente, a corda solta voa e a funda cai numa linha, longe das pernas; a mão acaba baixa, à esquerda | direita (60, -640, 900) |
| 30–38 | **agacha-se;** a direita puxa a funda para si; a esquerda entra na bolsa (34) e sai fechada (38) | tronco 30° |
| 39–45 | apanha o malhete e mete a pedra | palmas voltam a menos de 500 uma da outra |
| 46–54 | assenta na pose parada, desacelerando | |

**O plano da volta** é quase deitado: sobe 12° para a esquerda. Passa a **100 ou mais** acima do capuz e a 1,4 m de largura: um círculo inteiro, que é o que se lê a 52°. A corda
nunca passa entre a mão e a cabeça porque a mão está mais alta que o capuz.
Cancelável do 32. O jogo pode emendar o `run-loop` do 38 em diante: sai a correr com a pedra na mão, como no roteiro.

**Como calcular:** do 6 ao 20 a funda está esticada: anime o ângulo e ponha os ossos em linha reta, com o malhete 8° atrasado. Do 1 ao 5 e do 21 ao 45, cadeia de corpos pendurados, 8
passos por quadro, como no mangual do Pero. **Barreiras:** capuz (raio 150), tronco com capa (210), pernas (90), chão. Folga final: 40 à cabeça, 20 ao resto.

### `run-loop`: a capa quando ele corre agachado
- Tronco 38° à frente, quadril 110 mais baixo, passo de 900; o capuz vai com a cabeça, que olha em frente, e **não abana**.
- **Costas:** a capa deita-se nas costas até a cintura; dali para baixo o vento levanta-a 20° a 30°. Barra de trás entre z 260 e 520: o calcanhar passa por baixo dela, nunca a pisa.
- **Aba esquerda:** é a que tropeça. O antebraço esquerdo prende-a ao peito, junto com a pedra; a barra dela sobe para z 300 e bate por fora da coxa.
- **Direita:** já vai atrás, presa na correia.
- Atraso de 3 quadros na barra, 2 na bolsa. Meta: perna fora do pano **0** atrás e no lado esquerdo; na frente a capa é aberta e a perna **aparece**, é o esperado.

### `death`: tropeça na capa do irmão
| Quadros | O que acontece |
|---|---|
| 1–6 | o golpe torce-o; a funda escapa das mãos e cai à direita (9), a pedra rola 250 e para no 26 |
| 5–17 | tenta fugir: três passos curtos para a frente, muito baixo, cada vez mais curtos (0,7 m ao todo) |
| 16–20 | **pisa a própria barra**; a capa estica das costas ao pé e o **capuz é arrancado para trás** (17–22) |
| 19–30 | cai a correr: joelho esquerdo no 24, mão direita no 25, peito no 29; desliza 80 e para no 33 |
| 27–44 | a capa chega depois: enche, passa-lhe por cima e pousa nas costas e para o lado esquerdo, aberta em leque |
| 34–54 | o braço esquerdo estica-se para a frente, dedos abertos; o joelho direito sobe para o lado e fica; a cabeça vira para a esquerda |
| 55–72 | a capa murcha até o 60; **tudo parado** do 62 em diante |

**Repouso:** de bruços, como quem ainda corre: braço esquerdo à frente, joelho direito dobrado para fora a 70°, perna esquerda esticada, **capa aberta sobre as costas**. Ponto
mais alto, a bolsa ou as costas, em z **até 330** (estimado). A cabeça está **nua** pela primeira vez: cabelo escuro numa ponta da mancha clara, pernas listradas na outra. A 52° é
um corpo, não um pano: por isso a barra não passa do joelho direito nem cobre os pés.

Sem sangue. Ocupa 1,75 × 1,0 m; com a funda, até 1,9 × 1,5.

**As mortes já usadas e onde esta entra:** Estêvão, lado direito, esticado; Constança, de lado para a frente, saia em volta; Maria, de frente, reta, pá ao lado; Domingos, de costas,
estreito, sob o couro; Martim, lado esquerdo, encolhido; Pero, lado esquerdo, escorregado de sentado; Catarina, de costas, em estrela; Guiomar, de frente, sobre a tampa. **Afonso:** de
frente **em corrida**, com um joelho para fora e coberto pela capa. É o único que cai em movimento.

## 8. Ossos extras e encaixes
**Doze** além dos 52, o teto: os seis da funda (seção 4); `sec_bolsa` (filho de `Hips`); `sec_capuz` (filho de `Neck`); `sec_capa_T1`, `T2` (costas); `sec_capa_E1`, `E2` (aba
esquerda).
- **Capa:** os quatro nascem de `Spine2`: `1` com pivô em z 1010, `2` em z 640. Acima de z 1010, pesos de `Spine1`, `Spine2` e `Shoulder`, com `Arm` até 25% na pala. A aba direita
  segue as costas.
- **`comum/saia.py` precisa de um ajuste:** ele prende ao quadril todo osso sem pai na lista (`ancora`). Para a capa, tem de usar o pai declarado, `Spine2`. O resto serve: os nomes
  acabam em E e T, que ele já lê; ponha a camisa, a calça e as faixas em `pernas`, para o tronco também empurrar.
- **Capuz posto:** `sec_capuz` copia `Head` a 100% até 20° de giro e 75% daí em diante. **Capuz caído:** gira 105° para trás em volta de (0, 35, 1375), com escala até 1,08 no quadro em que
  passa pelo alto da cabeça, para não raspar no cabelo.
- **Na `death`** a capa usa giro, posição e escala (0,5 a 1,2) nos `2`. Limites: pano no chão até 10; nenhum vértice da capa dentro do corpo mais de 8 em repouso.

**Encaixes para troca:** cabeça, peito (capa, bolsa), braços, pernas (faixas), pés, arma (os seis ossos da funda saem juntos). Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto |
| Cabelo | `mechas.calota`, `plantar`, `sobrancelhas` | corte à faca, cabeça inteira |
| **Capa** | `roupa.Saia` para as dobras; `avental.folha` para o pano aberto com espessura; `corpo.desfazer` | peça nova: fendas dos braços, aba presa atrás |
| **Capuz** | `panos.lenco`, com a abertura do rosto | bico mole; serve posto e caído |
| Gola, camisa | `cabeca_pano.Gola`, `roupa.casca_pano`, `manga` | — |
| Calça | `roupa.calca` | — |
| **Faixas de perna** | `avental.assentar` e `correia` | sete voltas em espiral |
| Correia, cinto | `avental.correia`, `roupa.cinto` | — |
| Sapatos, remendo | `roupa.calcado`, `remendo` | — |
| **Funda** | dois ossos em cadeia do mangual, como método | cinco ossos e corda que solta |
| **Bolsa, chocalho, pedra, bainha** | `estudio/props_base.py` | peças novas |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, lenço, chapéu, saia de baixo.

## 10. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Dobras e fendas da capa, bico do capuz, voltas das faixas, bolsa com pedras, cordas, malhete | malha | malha simples; 5 voltas; 2 pedras na bolsa |
| Trança da funda, bainha solta, amolgado do couro, rebites | relevo; bainha em malha | cor e relevo |
| Barba rala, cicatriz, sol no rosto, poeira | cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Pequeno, agachado, na ponta dos pés | gota inclinada, calcanhar no ar, joelhos a 26° | baralho de formas: só ele pende para a frente sem estar curvado |
| Capa comprida demais, com capuz; bolsa | barra em z 300, ombro 45 caído, bainha começada; bolsa à esquerda | pastores de capa e capuz do séc. XIV |
| Chocalho entupido de lã | atado curto, imóvel, com lã na boca | chocalho de rebanho |
| Uma volta por cima, solta, apanha outra | volta de 1,4 m no 11 a 19, larga no 20, bolsa no 34 | giro horizontal por cima, o mais comum |

## Orçamento
Cheia: **17 000** de 18 000. Leve: **4 480** de 5 000. Por peça no `design.json`. O que sobrar vai para as dobras da capa.

## Notas para o Modelador
**Essencial, nesta ordem:** proporção de adulto; capa pesada com dobras e barra comprida; rosto à luz dentro do capuz; bolsa que sai do contorno; faixas claras; funda clara.
**Pode simplificar:** camisa sob a capa, costas da bolsa, bainha.
**Não incluir:** cajado de pastor, cão, ovelha, flauta, lâmina da faca, rosto na sombra, cinto por cima da capa, corda, osso, brilho.
**Corpo:** os prontos saíram atléticos. Quero magro e seco: confira antes de vestir.
**T-pose:** os braços saem pelas fendas; a funda fica esticada ao longo de Y, à altura da mão, com as duas cordas juntas. O capuz passa ~22 do crânio: ~1,61 m, dentro dos 5%.
