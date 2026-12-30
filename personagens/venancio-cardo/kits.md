# Venâncio Cardo: kits de armadura e arma

**A roupa não muda. Só trocam peças rígidas por cima dela.** São 6 níveis × 6 encaixes = 36 peças, e o
jogador mistura níveis à vontade. O contrato para máquina é o `kits.json`.

**Os níveis são os mesmos para todos os heróis:** de Couro, de Ferro, de Aço, Gravado, Encantado, do Abismo. O
**material e a cor** dizem o nível, iguais em qualquer classe. A **forma** diz o necromante: osso, vértebra, vela,
pena, sino. Só a arma tem nome próprio.

Quatro regras valem para tudo:
1. **Cada nível se lê por UMA mudança forte de material e luz**, igual em todas as peças dele.
2. **A forma-base é a mesma nos 6 níveis**: mesmo tamanho, mesma folga, mesmo osso. O desenho do nível entra por
   cima. O contorno só muda onde lê de longe.
3. **Cada peça repete um motivo da arma do mesmo nível.**
4. **Nenhuma placa sobre a saia** nem na ponta de um pano. Nada flutua em volta dele, nem fumaça.

Convenções: frente = -Y, esquerda dele = +X, medidas em mm, alturas (z) em m. Peito na pose de costura; o
resto em T-pose. Ângulo na cintura: 0° = frente, + = esquerda dele, 180° = costas. As medidas são de papel,
tiradas do `design.json` e do código do pano: **meça na malha e mantenha as folgas**.

## 1. O que é fixo e o que troca

**Fixo:** corpo, olhos, hábito inteiro, escapulário com bordado e franja, capuz e mozeta (pano e cor), corda,
cinto com argolas, faixa de linho, bota de pano, livro, corrente, tinteiro, crânio do cinto, rosário,
esqueleto e animações.

| Encaixe | Peça | Forma-base, igual em todos | O que sai do estado atual | Osso |
|---|---|---|---|---|
| `cabeca` | Máscara | meia-máscara dentro do capuz + **aro em volta do capuz**, com fecho na nuca | nada (hoje é vazio) | `Head` |
| `peito` | Ombreiras | 2 ombreiras (calota + 2 telhas), arreio, peça do peito, **vértebra-mestra** e **coluna com trilho** nas costas | ombreiras, correias, coluna | `Shoulder`, `sec_ombro_*`, `Spine2`, peso do pano |
| `bracos` | Braçadeiras | par com janela no dorso | braçadeira direita | `ForeArm` |
| `pernas` | Bacia | duas asas de osso ilíaco nos lados da cintura, sobre a corda e o cinto | nada (hoje é vazio) | `Hips` |
| `pes` | Botas | solado + biqueira sobre a bota de pano | as 12 tiras dos pés | `Foot`, `ToeBase` |
| `arma` | nome próprio | haste, pega, gancho e sino; a cabeça muda | cajado e sino | `RightHand`, `sec_campainha_1` |

**Estado atual = nível 0**, separado dos 6. **Encaixe vazio mostra a peça do nível 0.**

**Por que bacia, e não escarcela:** a saia abre uns 90 mm da cintura até a altura do livro. Uma placa pendurada
ou deita no pano ou o atravessa. A bacia fica **acima** da saia, presa só ao quadril: o pano se move por
baixo e nada fura ao andar ou ajoelhar. Lê de costas e de 3/4, alarga a cintura e é osso de necromante.

## 2. A escada

| Nível | A leitura, comum a todos os heróis | O osso do necromante | Arma | Motivo da arma nas peças | O que muda no contorno |
|---|---|---|---|---|---|
| 1 **de Couro** | couro gasto e bronze fosco | cru, amarrado com corda | Pá de Coveiro | rachadura costurada com corda | beirada mole e rasgada |
| 2 **de Ferro** | ferro escuro martelado, rebites, couro marrom | cintado de ferro | Tenebrário de Finados | vela apagada, cera escorrida | dois tocos de vela em cada ombro |
| 3 **de Aço** | aço claro polido, friso de latão | polido, com ponta de aço | Duas Penas | pena de aço com fenda | beirada em pontas de pena, para baixo |
| 4 **Gravado** | **arabesco dourado** cobrindo a chapa | riscado e dourado, dentro de janelas | Báculo do Abade | trepadeira e janela de quatro lobos | crista baixa no capuz, ombro mais alto |
| 5 **Encantado** | prata, **runas e cristais verde-água acesos** | prateado, com luz entre as vértebras | Lanterna dos Mortos | vela de cristal em arco ogival | cristais nos ombros e atrás do capuz |
| 6 **do Abismo** | **metal preto rachado de violeta**, espinhos | negro, rachado, vivo | Voz do Abismo | costela em garra | garras no capuz, nos ombros, nas costas e na cintura |

**3 e 4 não podem se confundir:** no 3 a chapa é clara e lisa e o latão é só um fio na borda. No 4 a chapa é
escurecida e o dourado cobre perto de metade dela.

### De costas e de cima, o ângulo do jogo
O pano cinza-osso do capuz e da mozeta é o fundo. Quatro coisas mudam em cima dele: o **aro** e o fecho da
nuca, as **ombreiras**, a **vértebra-mestra** entre elas e a **coluna**, que ganha um trilho de 70 de largura
(uns 6 px; hoje os ossos dão 2 ou 3).

| Nível | Aro e nuca | Vértebra-mestra | Coluna com trilho |
|---|---|---|---|
| 1 | tira de couro com nó | osso cru amarrado | retalhos de couro costurados com corda |
| 2 | aro de ferro rebitado, cera pingada na nuca | ferro com uma vela derretida | placas de ferro rebitadas, fio de cera no meio |
| 3 | aro de aço, 6 penas abertas em leque | bico de pena grande, para baixo | um par de penas curtas por vértebra, como espinha de peixe |
| 4 | aro com arabesco, crista até um broche | quatro lobos de ouro com osso | placas escuras com arabesco e friso de ouro |
| 5 | faixa de runas acesa em toda a volta, 6 cristais | ogiva com cristal aceso | faixa escura com linha de luz no eixo |
| 6 | 6 costelas em garra saindo da nuca | vértebra negra rachada, com espinho | **um par de costelas negras por vértebra**, 130 de ponta a ponta, luz violeta no eixo |

### O que se mexe
| Nível | Movimento | Como |
|---|---|---|
| 1 a 3 | só o sino | osso que já existe |
| 4 | uma tira de pergaminho com um nome, atada ao sino | mesmo osso do sino |
| 5 | a chama treme nos cristais; a luz das runas pulsa devagar (4 s) | força do brilho |
| 6 | a luz bate como um coração (1,2 s); o badalo do sino é a ponta da costela partida, numa corrente curta. A boca do crânio está aberta e parada; fazê-la abrir e fechar é ideia futura | brilho; osso do sino |

## 3. Paleta por nível

| Nível | Cores (as que se veem) |
|---|---|
| 1 | couro gasto **#7A5234**, bronze fosco **#7D6238** (metal, rug. 0,60), corda #8F7F62, osso cru #B8A983, madeira #584A3C |
| 2 | ferro **#4C5056** (metal, rug. 0,48), rebite #8A8E93, couro marrom **#5A3B27**, cera #D8CDAE, pavio #1F1E24, osso #CBBE9C, madeira #40382F |
| 3 | aço **#D0D6DD** (metal, rug. 0,16), latão **#C8A050** (metal, rug. 0,28), sulco #3E4550, couro escuro #3A281D, osso polido #E0D6BC, madeira #2A2624 |
| 4 | aço escurecido **#343942** (metal, rug. 0,36), ouro **#D2A24C** (metal, rug. 0,28), fundo de janela #17181C, osso #DACDA8, pergaminho #CBBE9C, madeira #2E211C |
| 5 | prata **#DDE5EA** (metal, rug. 0,20), esmalte escuro #12363A, runa e cristal **#3DFFC4**, chama #D9FFF4, osso prateado #C9D2D4, madeira #2B3038 |
| 6 | metal preto **#1E1A24** (metal, rug. 0,34), quina #7A6E8C, osso negro #342E3B, luz **#9A4DFF**, núcleo #E0C4FF |

O verde-água também é a luz dele: olhos, veias, livro e tinteiro nunca mudam. Até o nível 4 a armadura não acende
(só as órbitas do crânio do cajado, no 3 e no 4). No 6 a luz da armadura é outra, violeta.

## 4. Os conjuntos
Cada parágrafo **Prancha** serve para montar a imagem de ideias, de frente e de costas. A roupa é sempre a de hoje.

### 1. de Couro
**Prancha.** Um coveiro na peste de 1348. Couro castanho gasto, grosso, cortado à faca, com a beirada rasgada e uma
rachadura em cada peça, costurada com corda. Fivelas e argolas de bronze fosco. Máscara lisa de couro contra o cheiro
das covas. Arreio de carregar caixão, cruzado numa argola de bronze. Nos lados da cintura, dois ossos ilíacos crus,
amarrados com corda. **De costas:** a tira do capuz com um nó, uma vértebra crua amarrada entre os ombros e a coluna
sobre retalhos de couro. Na mão, a pá de cova de canto quebrado. Fosco, pobre, útil.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara de Couro** | couro liso, sem bico, costura no meio; aro de couro torto com nó atrás e 2 pontas de 60 coladas no capuz |
| **Ombreiras de Couro** | couro de 8, beirada rasgada, rachadura de 90 costurada em X; tiras de 40 com fivela de bronze; **argola de bronze Ø 54** no peito; vértebra-mestra e coluna de osso cru; trilho de couro costurado |
| **Braçadeiras de Couro** | couro em 3 voltas, amarrado com corda |
| **Bacia de Couro** | ilíacos de osso cru, um lascado, com capa de couro na borda de cima e corda |
| **Botas de Couro** | biqueira e sola de couro grosso, 2 voltas de corda |
| **Pá de Coveiro** | lâmina de madeira rachada e costurada, sapata de bronze fosco sem um canto |

### 2. de Ferro
**Prancha.** O ofício dos mortos, depois que as velas se apagam. Chapa de ferro escuro, grossa, com marca de
martelo, cintas e rebites grandes sobre couro marrom. Em cada ombro, dois tocos de vela apagados, com a cera clara
escorrida na chapa. No peito, um castiçal em triângulo. Meia-máscara com cinco fendas. **De costas:** aro rebitado
com cera pingada na nuca, uma vela derretida entre os ombros e a coluna em placas de ferro rebitadas. Na mão, o
castiçal grande com sete velas em escada: a do meio, inteira, é a dele; as gastas são dos irmãos. Pesado e apagado.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara de Ferro** | 5 fendas verticais de 6; aro com 9 rebites; cera pingada na frente e na nuca |
| **Ombreiras de Ferro** | chapa martelada, 2 cintas de 22, rebites Ø 10; **2 velas apagadas** (Ø 32 × 50 e Ø 28 × 32) na quina de fora, com escorridos de 16 a 28; triângulo vazado de 90 no peito; vértebra-mestra e trilho de ferro |
| **Braçadeiras de Ferro** | 3 cintas rebitadas sobre couro marrom; um escorrido de cera por fora |
| **Bacia de Ferro** | ilíaco de osso com aro e 2 cintas de ferro; um toco derretido na borda |
| **Botas de Ferro** | solado cravado, biqueira com uma cinta |
| **Tenebrário de Finados** | triângulo de ferro vazio, de 407 de largo, com 7 velas apagadas em escada, cada uma na sua altura |

### 3. de Aço
**Prancha.** Os mortos escritos em aço. Chapa clara, espelhada, lisa, de aresta viva, com um fio de latão na borda. A
beirada das ombreiras é uma fila de penas viradas para baixo, com fenda manchada de tinta. No peito, um bico
de pena grande. A meia-máscara é uma mandíbula de aço. **De costas:** seis penas de aço abertas em leque na nuca, um
bico de pena entre os ombros e a coluna em espinha de peixe, com um par de penas curtas em cada vértebra. No cajado,
duas penas em V com o crânio do abade no meio. Elegante e frio: ave de mau agouro.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara de Aço** | mandíbula com 10 dentes sulcados; aro com fio de latão; **3 penas por lado** (90, 75 e 60) que nascem do fecho da nuca, deitadas no capuz para fora e para baixo |
| **Ombreiras de Aço** | beirada das 3 placas em **penas** (5, 5 e 4, de 34 de largura, pontas 22 além da chapa), fio de latão de 7; **bico de pena** de 64 × 104 no peito e outro, de 96 × 84, atrás; um par de penas de 48 por vértebra |
| **Braçadeiras de Aço** | 3 penas compridas que apontam para o cotovelo, 2 anéis de latão |
| **Bacia de Aço** | asa de aço com a borda de trás em 3 pontas de pena, fio de latão |
| **Botas de Aço** | biqueira de 3 lâminas com fenda no meio |
| **Duas Penas** | duas penas de aço em V, raque de latão, e o crânio, de boca atada |

### 4. Gravado
**Prancha.** O tesouro com que Dom Ourique devia ter sido enterrado. Aço escurecido coberto de arabesco dourado: uma
trepadeira de margem de livro iluminado, que enche a chapa, com friso de ouro largo em toda beirada. Em cada peça há
uma janela de quatro lobos com um osso de verdade dentro. **De costas:** uma crista baixa de ouro desce pela costura do
capuz até um broche na nuca, a janela maior fica entre os ombros e a coluna corre em placas gravadas de borda dourada. No
cajado, um T de ouro com o crânio em cima. Rico e fechado, como cofre.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara Gravada** | arabesco na máscara e no aro, friso de 8; **crista** de ouro de 34 × 16 com 7 brotos redondos, da testa a z 1,60 na nuca, onde fecha num broche de quatro lobos Ø 62 |
| **Ombreiras Gravadas** | calota com 5 gomos (12 mais alta), arabesco em toda a chapa, friso de 12, **janela Ø 64 com osso**; medalhão Ø 96 no peito; **medalhão Ø 88** na vértebra-mestra; trilho gravado com friso de 9 |
| **Braçadeiras Gravadas** | 2 anéis de ouro de 14, moldura de ouro na janela, arabesco |
| **Bacia Gravada** | arabesco, friso de 12 e janela Ø 48 com osso |
| **Botas Gravadas** | biqueira com friso e arabesco |
| **Báculo do Abade** | T de ouro com duas voltas, crânio em cima |

### 5. Encantado
**Prancha.** Os irmãos voltam para cantar, e a luz dele passa para a armadura. Prata clara cortada por **faixas escuras
com runas verde-água acesas**, da mesma escrita do livro: em volta do capuz, nas telhas dos ombros, nos braços, na
cintura. Velas de cristal com a chama dentro crescem na quina dos ombros e no peito. **De costas:** a faixa de runas dá
a volta no capuz, seis cristais abrem em meia coroa na nuca, uma ogiva acesa brilha entre os ombros, e a coluna é uma
linha de luz até embaixo. No cajado, uma torre de prata e fêmures, acesa.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara Encantada** | aro de prata com faixa de esmalte de 26 e runas em toda a volta; na nuca, **6 cristais** (70, 60 e 45 por lado) para trás e para fora |
| **Ombreiras Encantadas** | ogiva de esmalte com runa na calota; **faixa de runas em cada telha**; **3 cristais** (42, 64 e 38) na quina de fora; lanterna de 86 × 106 no peito; **ogiva com cristal** de 40 × 64 na vértebra-mestra; trilho de esmalte com luz de 16 no eixo |
| **Braçadeiras Encantadas** | 5 arcos ogivais sobre esmalte, uma runa em cada |
| **Bacia Encantada** | asa de prata com faixa de runas e uma vela de cristal de 40 na borda de trás |
| **Botas Encantadas** | biqueira ogival de prata e fio de luz no solado |
| **Lanterna dos Mortos** | torre de fêmures e prata com cristais acesos |

### 6. do Abismo
**Prancha.** A coluna que ele leva nas costas acordou e abriu as costelas. Tudo preto, com quina clara, cortado por
rachaduras violeta acesas. No peito, um esterno partido mostra um núcleo que bate como coração, com três pares de
costelas que se erguem do pano. Espinhos baixos deitados para fora nos ombros. Mãos de osso negro agarram os antebraços.
**De costas, é onde ele mais assusta:** seis costelas saem da nuca, abraçam o capuz e acabam em garras abertas; a coluna
inteira virou uma caixa de costelas negras, com a luz violeta correndo no eixo; as asas da bacia têm garras. O cajado é uma
espinha que acaba em garra. Dentro, o crânio do abade arrebentou a tira que o calava e abre a boca. Tem de assustar já em
preto chapado.

| Peça | O que entra na forma-base |
|---|---|
| **Máscara do Abismo** | mandíbula negra com luz entre os dentes; aro rachado, partido na testa; **3 pares de costelas** (22 × 14, ponta de 8) em volta do capuz, com a face de dentro acesa |
| **Ombreiras do Abismo** | placas negras rachadas; **espinhos baixos para fora: 3 na calota (55, 45 e 35), 2 em cada telha (40 e 30)**; **esterno partido** com fenda acesa de 30 × 100 e 3 pares de costelas; vértebra-mestra com espinho de 34; na coluna, **um par de costelas por vértebra**, de 130 de ponta a ponta em cima a 84 embaixo, e luz de 24 no eixo |
| **Braçadeiras do Abismo** | uma mão de osso negro agarra o antebraço, luz entre os dedos; 3 espinhos de 26 deitados para o cotovelo |
| **Bacia do Abismo** | asa de osso negro com **3 garras** na borda de trás e uma fenda acesa |
| **Botas do Abismo** | biqueira negra rachada, 3 garras curtas |
| **Voz do Abismo** | haste de vértebras, garra de 6 costelas, crânio que abre a boca |

## 5. Onde cada peça encaixa
As armas têm as medidas em `cajado.md`, seção 5.

**Máscara** (tudo 100% `Head`)
- **Meia-máscara:** dentro do capuz, do meio do nariz até 8 sob o queixo, 5 da pele, 3 a 4 de espessura. A borda
  de cima fica **14 ou mais abaixo dos olhos**, e sobram 8 até a beirada do capuz. Cobre a barba.
- **Aro:** por fora do capuz, volta inteira, 40 de altura, 4 de espessura. Na frente passa 6 acima da beirada; dos
  lados e atrás segue em z ~1,68, acima das pregas da nuca. **Fecho** de 60 × 70 atrás, com o centro em z 1,66. Fica só
  onde o capuz é 100% `Head`: conferir os pesos. **Não desce sobre a abertura.**
- **Crista, cristal e garra só do nível 4 em diante, e nada de ponta no alto.** Tudo cabe numa esfera de raio
  270 com centro em (0; 0; 1,66). As penas do 3 ficam deitadas (até 10 do pano).
- **Costelas do nível 6**, em m, lado esquerdo (espelhar), 22 por fora do pano até a garra. Raiz em (0,022; 0,150; 1,66).
  A de cima passa em (0,105; 0,11; 1,75) e acaba em (0,165; 0,03; 1,78). A do meio passa em (0,140; 0,08; 1,69) e acaba
  em (0,200; 0,01; 1,71). A de baixo passa em (0,140; 0,08; 1,62) e acaba em (0,195; 0,00; 1,63).

**Ombreiras, peito e costas**
- **Ombreira-base:** calota de 140 × 170 e 2 telhas de 48 (34 à vista), com as folgas de hoje. Sai a crista da omoplata,
  que é só do estado atual. Calota em `Shoulder`, telhas em `sec_ombro_*1` e `sec_ombro_*2`.
- **Altura livre sobre a mozeta:** até 14 com |x| de 105 a 160; até 48 de 160 a 220; até 75 de 220 em diante. Nada
  a menos de 105 do eixo. Vela, cristal e espinho só com |x| acima de 220, para fora. Largura total até 740.
- **Arreio:** o caminho das correias de hoje, com o peso da mozeta e sem `Arm`.
- **Peça do peito:** 100% `Spine2`, z 1,27 a 1,38, |x| até 50. No nível 6 vai de 1,22 a 1,38, |x| até 115, e abaixo da
  barra da mozeta fica 12 ou mais à frente do pano. Acima de z 1,35, até 18 de altura, por causa do queixo do capuz.
- **Vértebra-mestra:** no meio das costas, sobre a mozeta, 100 × 84, z 1,28 a 1,365, sobre a correia de trás. Rígida, com
  o **peso de um ponto só da mozeta** (o do centro dela), para subir junto quando o pano balança. Até 20 de altura (34 no 6).
- **Coluna:** as 14 âncoras e o sacro de `pano/ancoras_props.json`, no mesmo lugar. **Trilho:** uma placa por vértebra, 70
  de largura, 3 de espessura, com o peso da própria vértebra e 2 de vão até a próxima. No sacro, contorno de 8 em volta.
- **Costelas das costas (nível 6):** erguem de 8 a 22 do painel, sem encostar na barra da mozeta. Do cinto para baixo,
  até 100 de ponta a ponta.
- **Nuca livre:** com |x| até 100 e z de 1,39 a 1,50, nada passa de 5 da mozeta.

**Braçadeiras:** 100% `ForeArm`, de 22 a 140 acima do punho, 1,5 de folga, justas nas duas bocas, até 14 de altura (26
nos espinhos do nível 6, no lado de fora). Par espelhado, com a janela de 24 × 84 no dorso: à direita ela mostra a
veia acesa. A esquerda vive dentro da manga larga e não toca o rosário.

**Bacia:** 100% `Hips`. Uma asa por lado, de ±78° a ±143°, z 0,945 a 1,050, com uns 200 de
comprimento em volta e 105 de altura. Contorno de osso ilíaco: arco em cima, mais alto atrás, e um recorte embaixo.
- Assenta 6 por fora da corda e abre para fora até 26 na borda de cima. Presa por 2 grampos no couro do cinto.
- **Nunca abaixo de z 0,935:** ali começam as argolas e a saia solta.
- Para antes do painel das costas (146°) e deixa livre a frente, onde a mão descansa. Garra do 6 e ponta de pena
  do 3 crescem para trás e para fora, até 40, por fora do painel.
- Folga da pena do tinteiro: 20.

**Botas:** a bota de pano fica; saem as tiras. Solado de 12 e biqueira de 76. Biqueira em `ToeBase`, solado
dividido em `Foot` e `ToeBase`. Até 14 por fora da bota (36 nas garras), nunca abaixo do chão.

**Arma:** pega Ø 37 em ±70, ponteira em z 0, topo até 2 150, raio da cabeça até 178, sino em (0, -72, 1790).

## 6. Régua de construção
Com a figura a 150 px, 1 px = 12 mm. De longe leem o material, a beirada, o cristal, a garra e a **faixa** de luz.
A letra da runa e a folha do arabesco são para perto.
- **Cada material é a sua malha**, atravessando a de baixo. Dois materiais numa malha só dão divisa serrilhada.
- **Runa, arabesco e rachadura ficam na textura** (cor, relevo e brilho). Runa de 6 a 8 de traço e 18 a 24 de altura,
  em fila cheia, para a faixa inteira ler acesa. Arabesco com haste de 7 e folha de 14, cobrindo de 40 a 50% da chapa.
- **Rachadura do nível 6:** 3 a 6 no tronco e 2 nos ramos, 2 ou 3 troncos por placa, que continuam de uma placa para a outra.
  Entre dois troncos, 40 ou mais de preto liso. Assim lê como raio, e não como rede.
- Luz grande vem de **fresta de verdade ou cristal**: esterno, dentes, face de dentro das costelas, eixo da coluna, velas.
- Runas: letras latinas e cruz fina, a escrita do sinal do livro. As faixas do nível 5 dizem, legível,
  "REQVIEM AETERNAM DONA EIS". Nada de hebraico, árabe ou runa nórdica.
- Aço e prata precisam de ambiente para refletir; sem ele, viram cinza.
- Nada de elmo, gorjal, peitoral inteiro ou brasão (cavaleiro), nem de mitra, cruz grande ou estola (clérigo).

## 7. Triângulos

| Cabeça | Peito | Braços | Pernas | Pés, com a bota | **Conjunto** | Arma |
|---|---|---|---|---|---|---|
| 4 500 | 14 000 | 3 500 | 3 500 | 4 500 | **30 000** | 14 000 |

Orçamento, não medida. Medido hoje, o personagem com kit completo vai de 103 034 (nível 1) a 107 506 (nível 4). O limite com
kit é 110 000 (`limite_triangulos_com_kit`, no `design.json`); sem kit, continua 100 000.

## 8. Conferência
1. **Fileira de 7** (atual + 6), de frente, **de costas** e no ângulo do jogo, a 150 px: uma vez em cor e outra em preto
   chapado. Quem não conhece o personagem tem de dizer o nível pela cor.
2. Olhos acesos visíveis de frente com todas as máscaras.
3. `death` inteiro, com atenção de 31 a 83: capuz × ombreira, garras × ombreira, esterno × chão.
4. `idle-loop`, `walk-loop`, `run-loop`: manga esquerda × bacia; pena do tinteiro × bacia; túnica × borda de cima da
   bacia; mozeta balançando × vértebra-mestra e primeiras costelas da coluna.
5. `cast` e `summon`: braço levantado × velas, cristais e espinhos; ombreira × cajado com 30 ou mais.
6. Mistura: Ombreiras do Abismo com Máscara de Couro, Encantada e do Abismo.

**Ordem:** forma-base das 5 peças, sem desenho, conferida em todas as animações; depois os níveis 6, 1, 4, 5, 2 e 3.
Em cada um, ombreiras, coluna e arma primeiro.

## 9. Pontos fracos e dúvidas
1. **Bacia × manga esquerda** é o encontro mais arriscado. Se tocar, baixe a abertura de 26 para 10 dos dois lados.
2. **A mozeta balança nas costas.** A vértebra-mestra segue o pano, mas pode inclinar demais na corrida.
   Se inclinar, limite o tamanho a 80 × 70 antes de mexer na mola.
3. **Os pés quase não aparecem**, e a braçadeira esquerda some na manga. Não gastar tempo ali.
4. **A cera do nível 2 é motivo dele, não cor do nível.** Se de longe ela pesar mais que o ferro, encurte os escorridos.
5. **Pá e castiçal não têm o crânio do abade** (1 e 2). Respondido pelo roteiro: nesses níveis o crânio fica na
   igreja, porque Venâncio não quer juiz olhando. Ele volta ao cajado no nível 3.

As referências estão em `referencias.md`. Nenhuma peça foi copiada de jogo ou de outro personagem.

## 10. Versão para a câmera do jogo (`kits/glb_jogo/`)
Mesmos nomes de ficheiro, ossos, amarração, material e ações (diferença 0) que `glb_leve/`; troca-se um pelo outro. O que não está aqui usa-se da leve.

| Peça | Leve, triângulos | Jogo, triângulos | Vértices | KB |
|---|---|---|---|---|
| `corpo` | 16 250 | **8 777** | 13 544 → 8 390 | 2 389 → 2 163 |
| `arma_t0` | 3 890 | **2 780** | 4 391 → 3 545 | 453 → 414 |
| `peito_t1` | 4 866 | **2 723** | 5 541 → 3 814 | 490 → 430 |

- **Porque não desceu mais:** ele também aparece de corpo inteiro no ecrã de equipamento. Com 7 851 no corpo, os olhos, a lombada do livro e o pano sob as correias
  estragavam-se; com 1 828 no cajado, a caveira perdia a cara. O rosto e o livro ficaram com a malha da leve; os olhos, quase (67 de 79).
- **Forma:** pontos escolhidos entre os da leve, com os pesos deles; o pano recolhe até 4 mm onde a face larga furaria a peça de cima. Forro refeito como cópia da folha
  de fora. Texturas lidas outra vez da cheia, com o mesmo tamanho de antes (é por isso que os KB descem pouco).
- **Contorno na câmera do jogo**, 10 ações do `corpo.glb` e as aprovadas: pior 3 px (`cast`), 95% das vistas até 2 px. Sem buracos no pano de 0 a 54 graus, a toda a volta, em seis poses;
  o que muda são riscas na beira das pregas.
- **Encaixe:** medido com os kits `t0`, `t1`, `t1b`, `t2`, Manto e Da Cova. O corpo passa a ver-se por cima da peça em 1 px de média e 10 no pior (`t1b`, `scythe_spin`); no `t1`, com o peito também novo, 8 e 19.
- **Nota-se de perto:** contas do terço facetadas, manga e bainhas com cantos, corda da cintura menos torcida.
- **Por medir:** kits `t3` a `t6`; numa engine, nada.

```
python3 kits/jogo.py corpo      # 5 min
python3 kits/jogo.py pecas      # arma_t0 e peito_t1, 5 min
python3 kits/jogo.py medir      # mais de 1 h; ou só: medir ossos | jogo | perto | encaixe
python3 kits/jogo.py imagem     # provas/jogo.jpg, 8 min
```
