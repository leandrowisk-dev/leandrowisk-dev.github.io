# Senhorinha Fagundes, "a Três-Vidas" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"O esteio."** Uma mulher larga, direita, com as duas mãos em cima de uma vara cravada à frente dela. Não vai a lado nenhum: a terra é
que tem de passar por ela. O lenço claro faz dos ombros um telhado; no fundo do V, sobre o peito, está o papel que a segura ali.

## 1. Silhueta e leitura
- **Forma base: triângulo de ponta para baixo sobre um sino.** Ombros claros de 600, cintura de 430, saia azul que volta a abrir até 700.
- **Elemento marcante:** ponto branco da touca no meio de um triângulo cor de palha, cortado ao meio por uma linha escura e torta.
- **Proporção:** 1,70 m, ~7,5 cabeças. Ombro a ombro 420, sem roupa: larga de ossos, não gorda.
- **Assimetria:** é a mais simétrica do grupo, de propósito. Só a vara cai 4° para a direita, a bolsa fica 20 para a esquerda e o tamanco direito está mais gasto.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Triângulo do lenço | 35 × 29 px | 55 × 45 px | alargar o ombro 30; nunca descer a ponta |
| Touca | 10 × 12 px | 16 × 19 px | escurecer a lista à volta do pescoço |
| Lista azul da beira | 1 a 2 px | 2 a 3 px | até 32 |
| Bolsa | 7 × 7 px | 11 × 10 px | aumentar o canto do pergaminho |
| Saia | 41 px na barra | 64 px | clarear a crista |
| Vara | 67 × 2,6 px, quase toda **sobre** o corpo claro | 105 × 4 px | clarear a crista; Ø até 50 |

**Valores** (luminância linear; chão 0,03 a 0,05): touca **0,64**; palha 0,46; pele 0,31; azul **0,14**, crista 0,21; zambujeiro 0,07, crista 0,13; couro 0,06; encerado 0,04. A touca não
encosta na palha: entre as duas há pescoço, sombra e a lista azul. A vara é escura e quase some no chão; lê-se porque a câmera a põe por cima do lenço e da saia.

### Os quatro novos, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Soeiro**, 1,85 m | **meia-lua de um lado só** e disco escuro de Ø 380 | couro cru claro, sobre cinza de pedra | vara lisa e clara de 2,35 m **encostada no ombro**, inclinada para trás, com pano tijolo na ponta alta |
| **Dórdia**, 1,60 m | **sino claro fechado**, com fenda escura; asas de 1,25 m quando chama | linho cru | **nenhuma**: duas mãos abertas e um ponto amarelo |
| **Egas**, 1,88 m | **retângulo até o chão**, 48 × 71 px, com um arco de estanho | vinho, com fita clara | haste grossa de 2,05 m, riscada de claro, **em pé ao lado, com pedra redonda pendurada** e ferro no chão |
| **Senhorinha**, 1,70 m | **triângulo claro**, 35 × 29 px, com um ponto branco no meio | palha #CDB27A, sobre azul gasto #5D6A7C | vara de 1,85 m, escura e nodosa, **a prumo à frente do corpo**, duas mãos em cima, sem pano |

**As duas varas compridas:** a do Soeiro é clara, lisa, inclinada, passa meio metro acima do chapéu e acaba em pano. A dela é escura, torta, a prumo, passa só 150 acima da touca e tem ferro
nas duas pontas. Uma está atrás do corpo, a outra à frente.

### Por que não se confunde com os outros, nem em cinza
| | Senhorinha | Quem poderia confundir | O que separa |
|---|---|---|---|
| Pano claro nos ombros | triângulo que acaba no cinto | Dórdia: tudo de uma cor até o joelho | saia azul inteira à vista; vara |
| Pano amarelado no tronco | sem cruzar, sem nó, beira com lista | Catarina: X mostarda, escuro, com nó atrás | forma, valor (0,46 contra 0,28) |
| Cabeça clara | touca **justa**, sem ponta | Maria: lenço com nó, avental branco até embaixo; Pero: touca, curvado | branco só na cabeça |
| Palha | lã no ombro | Martim e Constança: chapéu de palha | é o ombro que é claro, não a cabeça |
| Mulher larga de saia comprida | quatro cores separadas | Guiomar: sino escuro inteiro, tampa | ombro mais claro que a saia |
| Azul | cinzento, 214° | Venâncio: verde-água e violeta que brilham | fosco, nunca verde, nunca aceso |

## 2. Corpo
- 60 anos, larga de ossos: ombro, anca e punho grossos, antebraço de quem lavra. Costas direitas como tábua. Busto discreto sob três panos.
- **Rosto simples:** quadrado, maçãs largas, boca direita e fechada, papada pequena, pálpebra pesada. Assimetrias: boca puxada para a direita, olho esquerdo mais fechado.
- **Cabelo** branco-acinzentado: 12 à vista na testa e 10 nas têmporas. O resto é volume da touca.
- **Pele** de sol e vento, com ruga funda na testa e em volta da boca. Mãos grandes, unha curta, nó dos dedos grosso.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Tamancos** | sola de pau 18, couro 3 / 6 | bico redondo, z 95; couro pregado à sola, seis cravos | — |
| 2 | **Vestido, corpo** | 3 / 10 | azul gasto, reto, sem marcar o busto; manga arregaçada 90, em rolo de duas voltas, até meio do antebraço | pela cabeça |
| 3 | **Vestido, saia** | 3 / — | do cinto a **z 90**: 500 na anca, **700 na barra**, 600 de fundo; roda de 2,3 m; doze pregas que nascem no cinto; beirada virada de 16 | mesma peça |
| 4 | **Bolsa do contrato** | 10 | ver abaixo | cosida no vestido |
| 5 | **Lenço de ombros** | 4 / 6 a 12 | a peça principal; ver abaixo | pontas metidas no cinto |
| 6 | **Cinto** | 42 × 4 | couro, z 1025, aperta 8, com franzido de 30 em cima e embaixo; **passa por cima das pontas do lenço** | nó de couro, sem ferro |
| 7 | **Touca** | 2 / 3 | linho branco, justa, cobre as orelhas; franzido curto na nuca; fita Ø 5 atada debaixo do queixo, 30 para a esquerda | fita |

### O lenço de ombros (a peça principal)
- Quadrado de lã de 1500 dobrado em triângulo. **~0,6 kg (calculado)**: grosso, macio, cai pesado e não voa.
- **De frente:** desce do pescoço em V, cobre os ombros e o braço até 110 acima do cotovelo, e as duas pontas estreitam até o cinto, **lado a lado, sem cruzar e sem nó**. Largura de fora:
  **600** nos ombros, 430 no cinto. O V tem 150 no pescoço, 190 em z 1240 e fecha em z 1050.
- **De costas:** o mesmo triângulo. A ponta cai solta até **z 820**, 200 abaixo do cinto, por fora dele.
- **Dobra da nuca** baixa, com 35 de sobra, longe da touca: o pescoço vê-se atrás.
- **Dobras:** cinco de cada lado, largas, em leque, que nascem no alto do ombro e correm para o cinto. Nenhuma na horizontal.
- **Lista azul** de 24, a 18 da beira, em toda a volta. Desenha o triângulo e separa a cabeça.
- **Ao erguer o braço,** o pano sobe com ele até 55% e dobra no ombro; a ponta do cinto nunca sai.
- Beira de 12 virada, sem franja. Avesso #8C774C.

### A bolsa do contrato
Pano encerado escuro, **130 × 160 × 10**, cosido em três lados com ponto claro de 6, centro em (20, -, 1235), **dentro do V**. Pala de 45 com um botão de osso Ø 16. **Um canto de pergaminho, 26 × 14,
sai do lado esquerdo.** Brilho de cera: é a única coisa lustrosa nela. O lenço nunca a tapa: 15 de folga de cada lado.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da touca, 12 acima do vestido: fundo de 45, entra até 30, pele escondida recuada 6, pesos da pele. A fita da touca passa por fora.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. A aguilhada
Zambujeiro, uma vara só, com a casca raspada. ~3,1 kg (calculado). `s` = distância a partir do pé.
| Parte | Medida |
|---|---|
| **Total** | **1850**, 150 mais alta que ela |
| **Diâmetro** | 50 embaixo, 45 na mão, 38 na ponta; ±4 de irregular |
| **Curva** | duas, suaves e opostas: 22 para um lado em s 600, 16 para o outro em s 1350 |
| **Nós** | **nove**, salientes 6 a 11, em s 300, 440, 620, 760, 940, 1290, 1420, 1560 e 1670. Nenhum onde as mãos pousam |
| **Pegas** | s 700 a 900 e s 1000 a 1260, lisas e polidas |
| **Ponteira** | s 1760 a 1850: alvado de 55 e bico de 35, Ø 9, ponta romba de 3 |
| **Pazinha** | s 0 a 150: ferro chato, **92 de largo**, 5 de grosso, fio gasto em curva; alvado de 50 |

- **Sem pano nenhum**, sem fita, sem couro: é a regra que a separa do Capataz.
- As curvas fazem um S muito aberto. Vista de cima é uma linha viva, não uma régua: régua é a do Egas.
- Prumo: a vara é rígida e pousa no chão. Nada pendura.

**Mãos** (centro da palma): parada, esquerda **1200** em cima e direita **1100** embaixo. `attack`: direita **750**, esquerda **1250**. `alert` e `call_group`: direita sozinha em **900**, perto
do meio do peso. `death`: direita em **1250**.
**Eixos:** `sec_arma` com origem na palma direita parada (s 1100), +Z para a ponteira.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `palha` | #CDB27A | **dominante de cima**: lenço | a colheita |
| `azul` | #5D6A7C | **dominante de corpo**: vestido; lista do lenço em `azul__lista` | o único luxo, já velho |
| `branco` | #D8D1BE | **acento**: touca, gola | casa em ordem |
| `zambujeiro` | #5C4733 | vara; sola em `zambujeiro__sola` | |
| `ferro` | #5E5B57 | ponteira, pazinha | |
| `encerado` | #3B342B | bolsa; canto em `encerado__pergaminho` | o contrato |
| `couro` | #5A4030 | cinto, tamancos | |
| `pele` | #BE947B | corpo | |
| `cabelo` | #B7B0A4 | testa, sobrancelha | |
| `olhos` | #55504A | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã do lenço | #CDB27A | #DDC696 | #8A733F | 0,95 | 0 | sarja grossa de 2,2, feltrada; pelo curto na beira; ombro direito mais ralo, da vara; avesso #8C774C | `pano`, com `caban`, fio maior |
| Lista | #56637A | #6C7990 | #353E4D | 0,95 | 0 | a mesma trama; borda serrilhada de fio | máscara das listas da Dórdia |
| Lã do vestido | #5D6A7C | #74808F | #303844 | 0,93 | 0 | sarja de 1,6; desbotado #7B858F nos ombros, joelhos e cotovelos; terra #8C7A66 nos 90 da barra | `pano`; `poeira` |
| Avesso da saia | #39414E | — | — | 0,95 | 0 | igual | `pano` |
| Linho da touca | #D8D1BE | #E4DECE | #9A927D | 0,88 | 0 | fio fino de 1,0; vinco passado a ferro de pedra; suor leve na testa | `linho`, com `hessian_230` |
| Pano encerado | #3B342B | #6A5E4C | #1F1B16 | **0,34**; dobra 0,24 | 0 | trama a ver-se por baixo; cera rachada em linhas claras nas dobras; canto esfregado da mão | `linho`, rugosidade nova |
| Pergaminho | #CDBB94 | #DCCDAA | #9A8960 | 0,60 | 0 | liso, dobra escura; **sem letra** | por código |
| Zambujeiro | #5C4733 | #846A4E | #33261A | 0,60; pega **0,36** | 0 | veio torcido, sulco de 1; nó mais escuro com olho claro; pega #76593D | `madeira`, parâmetros novos |
| Ferro | #5E5B57 | #94918B | #302E2C | 0,56; fio da pá 0,28 | 0,95 | martelado; terra seca na pazinha #8C7A66, 0,95 e **sem metal** | `metal(martelo)` |
| Couro | #5A4030 | #7C5B45 | #33231A | 0,60; quina 0,42 | 0 | grão de 0,6; bico raspado | `couro`, com `fabric_leather_02` |
| Sola de pau | #8A7050 | #A48A67 | #57442E | 0,78 | 0 | veio ao comprido; lama no canto | `madeira` |
| Pele | #BE947B | #CFA991 | #966653 | 0,62 | 0 | ruga na testa e na boca; mancha #A27A62; veia na mão | `pele_base`, `mao`, `rosto` |
| Cabelo | #B7B0A4 | #CFC9BE | #7A746A | 0,70 | 0 | penteado para trás, para dentro da touca | `cabelo` |

**O lenço é a maior área clara:** se parecer plástico, faltam o fundo da dobra até #8A733F na cor e o pelo na beira. **O azul puxa ao cinza** (aprovado assim) **e não pode ir para o verde:** matiz de 208° a 220° no render, saturação até 30%.

## 6. Pose parada: o esteio
Pés afastados 300, peso igual nos dois, tronco a prumo, queixo nivelado. **A vara cravada à frente, as duas mãos em cima dela, uma sobre a outra.** Ninguém mais no grupo segura a arma assim.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±175, 0, 1358) | estimado |
| Pé da vara | (20, -380, 0) | 80 à frente da barra |
| Direção da vara | (-0,07; 0,067; 0,995) | 4° para a direita e 4° para ela |
| Palma direita (s 1100) | (-57, -306, 1095) | a ~420 do ombro: 73% do alcance de 574 |
| Palma esquerda (s 1200) | (-64, -300, 1194) | a ~417 do ombro: 73% |
| Ponta | (-110, -256, 1841) | |

A 52°, a vara cai sobre o lenço e a saia, **nunca sobre a cara**. Cotovelos a 40 ou mais do tronco. Ocupa 0,75 m de lado; nada passa de 430 à frente dela.

## 7. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Vara |
|---|---|---|---|---|
| `idle-loop` | 110 | 3,63 | imóvel; do 40 ao 80 a cabeça vai da esquerda para a direita e para três vezes: conta as portas | cravada; os polegares sobem 6 com a respiração |
| `walk-loop` | 34 | 1,10 | passo de 480, inteiro, sem balanço; ombros nivelados; a esquerda balança 20° | na direita, a prumo: a pazinha pousa com o pé esquerdo, recua com o chão e ergue-se 70 |
| `run-loop` | 22 | 0,70 | marcha pesada, passo de 700, tronco 6° à frente; a esquerda segura a ponta do lenço no cinto | na direita, inclinada 20°, sem tocar no chão |
| `attack` | 40 | 1,30 | ver abaixo | |
| `hit` | 14 | 0,43 | **os pés não saem do chão**: o peito recua 40 e volta; a esquerda vai à bolsa; olha para quem bateu | cravada |
| `alert` | 36 | 1,17 | ver abaixo | |
| `call_group` | 46 | 1,50 | ver abaixo | |
| `death` | 80 | 2,63 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **0,87 m/s** a andar, **2,0 m/s** a correr. Em ciclo, nada passa de 600 à frente dela.

### `attack`: a estocada do esteio (acerto no 19 = 0,60 s)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–7 | a pazinha sai do chão; a direita corre a s 750 e a esquerda a 1250; a vara deita com o ferro para a frente. **Os olhos não largam o alvo** | |
| 8–12 | puxa a vara para trás, anca direita recua; joelhos dobram 15° | no 12: ponteira a (-100, -640, 1290) |
| 13–15 | **segura**: é o aviso, 0,10 s, bem à vista para quem joga o primeiro chefe | |
| 16–19 | a anca e os ombros rodam, os braços estendem: **estocada reta ao peito. Nenhum pé se move** | no 19: ponteira **(-60, -1000, 1330)**; esquerda (-186, -420, 1253); direita (-291, 64, 1189) |
| 20–23 | trava, com o peso atrás da vara; o lenço chega atrasado | bacia 90 à frente |
| 24–40 | recolhe; a pazinha bate no chão no 35 e as mãos voltam a cima | |

Janela de dano 18 a 21; cancelável do 26. A outra ponta sai 0,79 m para trás, em z ~1090. Do 1 ao 23 o jogo pode ignorar empurrões: nada a tira do lugar.

### `alert`: vi-te (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez. 5–13: **a direita ergue a vara por cima do ombro, com a ponteira a descer para a cara do inimigo**, como quem manda um boi; a esquerda bate de chapa na bolsa
do peito e fica. No 13: direita (-230, -250, 1700) em s 900; ponteira (-135, -1133, 1367); pé da vara (-320, 587, 2015). Segura até o 23; crava a vara no 33.
É a única que aponta **de cima para baixo**: Maria, Martim e Soeiro apontam da anca.

### `call_group`: dois dedos na boca, e aponta
| Quadros | O que acontece |
|---|---|
| 1–7 | a esquerda larga a vara e vai à boca: indicador e médio estendidos, os outros fechados |
| **9–16** | **assobia** (som no 9). Cabeça 6° para trás, peito cheio. A vara fica cravada na direita |
| 17–24 | a esquerda cai; a direita ergue a vara e aponta. **O chamado vale no 24 (0,77 s)** |
| 24–33 | segura, vara na horizontal: palma (-200, -330, 1380) em s 900, ponteira a 1,28 m. Não repete |
| 34–46 | crava a vara no 41 e volta as duas mãos |

Aberto do 9 ao 24: quem a ferir aí corta o chamado. No 9, palma esquerda em (35, -165, 1490).

### `death`: de joelhos, com a vara na mão
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe entra; a esquerda vai à bolsa e **não sai mais de lá**; a direita sobe a s 1250 |
| 9–24 | joelho direito no chão no 18, esquerdo no 24. A vara fica em pé; ela pendura-se nela |
| 24–38 | **de joelhos, direita, queixo erguido.** Tenta levantar-se uma vez, 40, no 32. Não se senta |
| 39–57 | a vara inclina para a frente e a pazinha escorrega para trás, à direita dela; ela vai com a vara: cotovelo esquerdo no 48, peito no 52, **a cabeça por último, virada para a direita, no 57** |
| 52–68 | o lenço assenta aberto nas costas; a saia desce sobre as pernas |
| 72–80 | tudo parado do 72 em diante |

**Repouso:** de frente para o chão, corpo reto, braço direito esticado para a frente com a vara na mão, esquerda debaixo do peito, sobre a bolsa. Ponto mais alto, o ombro esquerdo, em z até 330
(estimado). A 52°: o triângulo claro inteiro, ponto branco na ponta e a vara numa linha só com o corpo. Venâncio também cai de bruços, mas encolhido e escuro; Guiomar cai sobre a tampa.
Sem sangue. Ocupa 1,75 × 0,8 m; com o braço e a vara, até 2,8 × 0,9.
**Volumes rígidos ao deitar:** a bolsa é mole, 10 de grosso: achata a 6. O nó do cinto fica à esquerda, não na barriga. A vara deita **ao lado**, a 60 ou mais do corpo.

## 8. Ossos extras e encaixes
**Oito** além dos 52, 60 ao todo:
- `sec_arma` (mão direita);
- `sec_lenco_T` (filho de `Spine2`): a ponta das costas, solta do cinto para baixo. O resto do lenço segue `Spine2`, `Shoulder` e até 55% de `Arm`; as pontas da frente seguem `Hips`, no cinto;
- **saia, seis:** `sec_saia_FE` e `FD` seguem as coxas; **`sec_saia_F` no meio da frente e `sec_saia_T` no meio das costas** só obedecem ao peso; **`sec_saia_FF` e `TT`** saem deles a meio e vão
  até a barra.

**Por que os do meio:** de joelhos, o pano da frente tem de dobrar no chão (`FF`); de bruços, o de trás tem de cair entre as pernas (`T` e `TT`). Só com colunas sobre as pernas, a saia da
Catarina ficou 126 a 158 no ar.
- `comum/saia.py` já aceita: `cima` = FE, FD, F, T; `baixo` = FF, TT. `sec_lenco_T` não entra nesse cálculo, porque ele prende ao quadril: use os painéis presos a `Spine2`, como na capa do Afonso,
  depois da saia e com ela como obstáculo.
- **Passo:** andar 480, coxa até 18°, joelho atrás até 36°; correr 700, coxa até 26°, joelho até 55°. A barra está a z 90: não toca no chão em nenhum ciclo.
- **Metas:** perna fora 0 nos ciclos e em repouso, até 25 em trânsito; pano sem corpo por baixo até 30 do chão; pano dentro do chão até 10; lenço a 2 a 12 do vestido, nunca dentro dele.

**Encaixes para troca:** cabeça (touca), peito (lenço), braços, pernas, pés, arma. A bolsa fica sempre. Ver `design.json`.

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco`; `mechas.plantar`, `sobrancelhas` | dois dedos do assobio |
| Vestido | `roupa.casca_pano`, `manga`, `rolo_manga`, `costurar`, `Saia`, `malha_saia`, `beirada_virada` | — |
| Pesos da saia | `saia_perna.pesos`, com a coluna do meio **comum aos quatro novos** e os dois andares do Egas | — |
| Cinto, gola | `roupa.cinto`; `cabeca_pano.Gola` | — |
| **Touca** | `cabeca_pano.justo`; a touca do Pero, com a fita curta | franzido na nuca |
| **Lenço** | `panos.lenco`; os ombros do manto da Catarina; `avental.assentar` para o cinto por cima | triângulo sem cruzar |
| Lista | as listas de tear do véu da Dórdia | — |
| **Aguilhada** | `estudio/props_base.py`; `roupa.tubo` com raio irregular | nós, curvas, dois ferros |
| Tamancos | `roupa.calcado` | sola de pau |
| Queda | `pouso.cabeca`, `deita`, `braco` | — |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, chapéu, saia de baixo, manto cruzado.

## 10. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Dobras do lenço, ponta das costas, nós e curvas da vara, pazinha, rolos da manga, bolsa com canto | malha | malha simples; cinco nós |
| Pala e botão da bolsa, pesponto, franzido da touca, cravos do tamanco | relevo e cor | cor |
| Lista azul, terra da barra, rugas, veio | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Aguilhada grossa e nodosa, ponteira e pazinha, sem pano | 1,85 m, nove nós, dois ferros, a prumo à frente do corpo | ferro com alvado |
| Lenço de lã palha em triângulo, touca branca, sem chapéu | triângulo de 600, frente e costas, com lista azul; ponto branco no meio | touca de camponesa |
| Bolsa de pano encerado com o contrato | 130 × 160, escura e lustrosa, no fundo do V, com canto de pergaminho | prazo em três vidas |
| Põe a mão ali quando se zanga | `hit`, `alert`, `death` | |
| Nunca se senta | `death`: de joelhos, direita, e depois de frente | |
| Assobia e aponta; não repete | `call_group`: 9 e 24 | |

## Orçamento
Cheia: **16 100** de 18 000. Leve: **4 270** de 5 000. Por peça no `design.json`. O que sobrar vai para as dobras do lenço e as mãos.

## Notas para o Modelador
**Essencial, nesta ordem:** triângulo largo e claro; touca branca separada dele; vara escura à frente com as duas mãos em cima; bolsa no fundo do V; saia azul que abre.
**Pode simplificar:** vestido debaixo do lenço, dentro dos tamancos, cabelo sob a touca.
**Não incluir:** avental, chapéu, chaves, pano ou fita na vara, nó no peito, franja, letra no pergaminho, bengala, corcunda.
**Corpo:** larga de osso: 420 de ombro a ombro **antes** de vestir. Aos 60 anos está direita; a idade vem do rosto, do cabelo e das mãos.
**T-pose:** a vara fica deitada ao longo de Y, à altura da mão; o lenço sobe com os braços e as pontas ficam no cinto. A sola soma 18 e a touca 3: ~1,2%, dentro dos 5%.
