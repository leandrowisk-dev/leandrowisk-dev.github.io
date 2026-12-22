# Venâncio Cardo: armadura v3 (osso, ferro negro e couro)

O usuário aprovou três peças novas: ombreiras, cinto e braçadeira. Capuz, mozeta,
escapulário e coluna das costas ficam. Este arquivo é a especificação; o contrato está no
`design.json` (`pecas`).

**Ideia:** não é armadura de guerra, é **relicário vestido**. Osso, ferro e couro são os
mesmos materiais do cajado e do livro, agora no corpo. Da referência técnica vem só o método:
materiais diferentes lado a lado, telhas sobrepostas, rebite onde há carga e ferragem presa
no cinto. Nenhuma peça dela entra.

**Convenções:** frente = -Y, esquerda dele = +X, medidas em mm (z em m, T-pose). "Pose de
costura" = `POSE_COSTURA` do `simular_pano.py` (braços baixos). No cinto, as posições são mm
de arco a partir do centro da frente (+ = esquerda dele); os ângulos são aproximados, para
um perímetro de ~930 mm. As posições vêm das medidas gravadas em `pano/receita.json` e
`props.md`, não de um render: **meça sobre o pano novo e mantenha as folgas**.

## 1. Ombreiras (`ombreira_esquerda`, `ombreira_direita`, `ombreira_correias`)
**Desenho próprio: a omoplata.** A placa de cima tem a forma de uma omoplata humana, com a
crista atravessada e a ponta chata (acrômio) na quina do ombro. É essa quina, com dois
degraus abaixo, que lê na silhueta. Sem espinhos, sem caveira, sem dente de serra.

### Placas (3 por ombro, em telha: a de cima cobre a de baixo)
| Placa | Comprimento total | Visível | Largura em volta | Afastamento da mozeta (face de dentro) | Lascas na borda de baixo |
|---|---|---|---|---|---|
| 1 Omoplata | 140 (78 sobre o ombro + 62 caindo) | 140 | 170 (~190° do braço) | 11 | 5 |
| 2 | 48 | 34 | 150 (~170°) | 5,5 | 4 |
| 3 | 48 | 34 | 130 (~150°) | 1 a 2 | 3 |

- Sobreposição de 14 mm. Osso com 4,5 mm de espessura e parede visível na borda.
- Do acrômio até embaixo são 130 mm. O conjunto **fecha para dentro**: a placa 3 encosta
  no pano. Boca em sino é proibida.
- **Crista da omoplata:** 118 mm de comprimento, 9 mm de altura e 7 mm de largura no topo.
  Vai de trás e de dentro para fora e para a frente e termina no acrômio (26 × 16 mm,
  arredondado), que passa 8 mm da linha do ombro.
- **Borda de baixo:** osso quebrado, com lascas largas e irregulares (14 a 30 mm de largura,
  3 a 9 mm de fundo) e trechos lisos entre elas. Nunca dentes iguais.
- **Rachadura:** no máximo 1 por placa, 25 a 40 mm × 0,4 mm, saindo de um rebite, só na
  normal.

### Ferro
- **Moldura** em canal U (aba visível de 7 mm, 2,5 mm de espessura): em toda a volta da
  placa 1, menos a borda de baixo, e só nas laterais das placas 2 e 3. A borda de baixo é
  sempre osso nu: osso claro, sombra e osso claro fazem os degraus lerem de longe.
- **Rebites** Ø 7 mm, cúpula de 2,5 mm: 7 na placa 1, 4 na 2 e 4 na 3. São 15 por ombro,
  todos sobre a moldura.

### Correias
- Couro de 22 × 3 mm, **por cima da mozeta e por baixo do capuz**. Formam um arreio em volta
  do pescoço e não passam pela axila nem prendem o braço.
- **Frente:** de cada canto da frente da placa 1 até o centro do peito, z ≈ 1,33, onde se
  prendem num **colchete de capa** de ferro (gancho e olhal, 42 × 18 × 4 mm).
- **Costas:** de um canto de trás ao outro, z ≈ 1,36.
- Cada ponta: chapinha de ferro de 24 × 18 mm sob a moldura, com 1 rebite.

### Posição, convivência e largura
- Peça grande **simétrica**: modele a esquerda e espelhe.
- Borda de dentro a ~105 mm do eixo do pescoço e **≥ 15 mm** da descida do capuz.
- Sob a placa 3 aparecem **35 a 45 mm de barra da mozeta**, com as pregas abrindo.
- **Largura máxima 0,60 m** entre as faces de fora das placas 1, na pose de costura. A mozeta
  de hoje tem 0,692 m: o ganho vem de assentar o pano sob a placa (seção 5), não de
  encolher a placa.

### Ossos e pesos
Placa rígida segue **um osso só, a 100%**. Misturar Shoulder e Arm nela encolhe a peça
(~17% com 30% de Arm e o braço a 75°).

| Parte | Osso (100%) | Movimento |
|---|---|---|
| Placa 1 com moldura | `mixamorig:LeftShoulder` / `RightShoulder` | segue a clavícula |
| Placa 2 | `sec_ombro_E1` / `sec_ombro_D1` (pai Shoulder, pivô na junta do braço) | 35% da rotação do Arm desde a pose de costura, limite 26° |
| Placa 3 | `sec_ombro_E2` / `sec_ombro_D2` (pai Shoulder, mesmo pivô) | 65%, limite 49° |
| Correias e colchete | pesos do ponto da mozeta onde assentam | Arm = 0 |

- As placas 2 e 3 são **concêntricas** na junta do braço. Com o braço levantado, elas deslizam
  para baixo da placa 1, que não sobe até o capuz.
- São 4 ossos extras. No FBX Mixamo, as três placas vão a 100% em Shoulder.
- Modele na pose de costura e leve ao descanso pela inversa do osso, como o cajado.

## 2. Cinto (`cinto_couro`, `cinto_argolas`)
- **Faixa:** 50 mm de largura, 5 mm de espessura, centro em **z = 0,958** (0,933 a 0,983),
  em tira cônica que assenta nas duas bordas.
- **Corda:** continua em z = 1,000, com o nó a -40°. Fica encostada **logo acima** do cinto,
  com 4 mm de vão. A ponta longa desce por cima do couro até z ≈ 0,62; a curta fica livre e
  termina em nó em z ≈ 0,80.
- **Camadas:** por cima da saia e do escapulário da frente e **por baixo do escapulário das
  costas**. A coluna não é cortada.
- **Pesos:** 100% Hips.
- **Acabamento:** borda boleada de 1 mm, sulco duplo a 4 e 7 mm das bordas e pesponto claro (#8C7B5E).

| Posição (mm) | Elemento | Medidas |
|---|---|---|
| 0 | **Fivela em ogiva deitada** (arco de claustro, ponta para a esquerda dele) | 66 larg × 62 alt, barra de 8 mm, pino Ø 6 mm; passa 6 mm de cada borda do couro |
| -33 a -70 | Chapa da fivela | 37 × 44 × 2,5 mm, 4 rebites Ø 7 |
| ~-95 (-40°) | Nó e pontas da corda | por cima do couro |
| +30 a +125 | Ponta do cinto, **justa, sem ponta pendurada** | 5 furos Ø 5 mm a cada 24 mm (textura), pino no 3º; biqueira de ferro de 22 mm em ogiva |
| +52 e +92 | Passadores | couro de 14 mm e ferro de 10 mm |
| **-160** (~-64°) | Argola do **tinteiro** | ver abaixo |
| **-265** (~-100°) | Argola do **crânio do peregrino** | ver abaixo |
| **+160 e +250** (~+64° e ~+95°) | Argolas do **livro** | ver abaixo |

**Argola (4 iguais):** ferro em D, vão interno de 24 mm, arame Ø 5 mm, numa presilha de couro
de 20 mm dobrada na borda de baixo do cinto, com 2 rebites Ø 7. Fundo da argola em z ≈ 0,912.

**O que pende delas:**
- **Tinteiro:** a tira de couro que já existe passa na argola; boca em z ≈ 0,885. Folga de 6 mm
  da saia e ≥ 20 mm da ponta da corda.
- **Crânio:** cordão do arreio na argola; centro em z ≈ 0,76, face 45° para a frente. Folga ≥
  30 mm do tinteiro. Ele sai da ponta curta da corda.
- **Livro:** a corrente vai de uma argola à outra em **V raso** (2 elos de cada lado) e o livro
  pende do meio, pela argola da capa, em z ≈ 0,885. Topo da capa em ~0,872 e centro em
  z ≈ 0,735 (aceito de 0,72 a 0,76). O toco partido fica. **Saem as 2 voltas na corda.**

## 3. Braçadeira (`bracadeira`): antebraço DIREITO
À esquerda ela sumiria na manga pendente e brigaria com o rosário. À direita ela conta
história: **ferro para segurar a necrose que sobe**. É curta e **aberta no dorso**, então
o braço nu, a faixa de linho e as veias continuam lendo.

- **Lugar:** de 22 a 122 mm acima da junta do punho. Acima dela sobra a metade de cima do
  antebraço nua, até a faixa de linho.
- **Couro:** 100 mm de comprimento, 3,5 mm de espessura, 1 a 1,5 mm da pele, com a
  conicidade do braço. Beirada virada de 2 mm nas duas bocas, **sem abrir**.
- **Janela:** fenda de 24 mm de largura e 84 mm de comprimento no dorso, sobre a veia
  principal. A pele azul e a veia acesa aparecem dentro dela.
- **Grade:** 3 tiras de ferro de 11 × 2,5 mm atravessam a janela a 20, 50 e 80 mm da borda do
  punho. Cada uma cobre ~150° e tem 1 rebite Ø 6,5 em cada ponta.
- **Lado de dentro:** fechada por cordão de couro cruzado (5 cruzamentos, relevo de 2 mm).
- **Pesos:** 100% `mixamorig:RightForeArm`. As veias não mudam: passam por baixo do couro e
  reaparecem acima dele.
- **Conferir:** a pena do tinteiro a ≥ 30 mm do ferro, na pose e no `idle-loop`.
- **Assimetria mantida:** cortina e rosário claro à esquerda; linha, azul aceso e ferro à
  direita. Não existe par no outro braço.

## 4. Materiais
| Parte | Chave | Hex | Metálico | Rugosidade | Desgaste |
|---|---|---|---|---|---|
| Placas | `osso__placa` | #CBBE9C | 0 | 0,62 (0,55 na crista, 0,72 na quebra) | crista polida ×1,0; miolo ×0,85 a 0,95; quebra porosa ×0,60; sombra ×0,55 em 6 mm sob cada telha |
| Moldura, rebites, fivela, argolas, grade, colchete | `ferro__negro` | #8A8C90 | 1,0 em toda a peça | 0,38 (0,28 na quina, 0,50 no fundo) | ferro enegrecido a óleo: fundo ×0,42; quina e rebite ×1,0; ferrugem não metálica ≤ 10%, só nas juntas |
| Cinto, correias, presilhas, braçadeira | `couro` (**cor nova**) | #4A352A | 0 | 0,62 (0,48 onde roça) | borda gasta ×1,5; vinco escuro ×0,6 junto à fivela e aos furos |

- **`couro` é a única cor nova.** O couro preto do livro (`tinta_preta__couro`) sumiria sobre o
  escapulário preto. Com ela a paleta vai a 11 cores.
- **Por que `ferro__negro` e não o `ferro` do sino:** o do sino tem 50 a 65% de carepa fosca e
  lê como pedra. Aqui o metal é escuro, mas reflete. Precisa do ambiente do bloco
  `apresentacao`; sem ele fica preto chapado.
- Desgaste de quina com força 0,2 a 0,25. Sem lama, sem craquelado e sem dourado.

**Contraste com os panos** (luminância linear):
| Encontro | Valores | Separa por |
|---|---|---|
| osso × mozeta | 0,52 × 0,13 | valor, 4× |
| ferro × osso | 0,11 × 0,52 | valor, ~5×, e brilho |
| ferro × mozeta | 0,11 × 0,13 | brilho; por isso a moldura nunca toca a mozeta sem osso ao lado |
| couro × escapulário | 0,042 × 0,014 | valor, 3×, e cor quente |
| couro × túnica | 0,042 × 0,042 | **só cor quente e brilho**: a corda cinza em cima e a quina gasta fazem o recorte |
| couro × mozeta | 0,042 × 0,13 | valor, 3× |
| couro × necrose | 0,042 × 0,15 | valor, 3,5×, e quente contra frio |

## 5. O pano reage à peça
Sem isto a armadura parece colada.
- **Mozeta sob as placas:** assentada a ≤ 4 mm do que está embaixo, pregas ≤ 3 mm (hoje chegam a
  52), transição de 25 mm na volta. Abaixo da placa 3 as pregas reabrem até ~10 mm. O pano sob
  cada placa recebe **os mesmos pesos da placa**: assim ele não fura o osso com o braço
  levantado.
- **Mozeta sob as correias:** sulco de 3 mm na largura da correia, com lábio de 2,5 mm de cada
  lado. 3 dobras curtas (40 a 60 mm, 4 mm de altura) convergem para o colchete e para cada
  canto da placa.
- **Túnica acima da corda:** franzido vertical de 2,5 a 3,5 mm, a cada 14 a 22 mm, que nasce em
  z = 1,013 e some em 45 mm. Fundo da prega ×0,8 na cor.
- **Saia:** cós preso até z = 0,925 (sob todo o cinto), comprimido a ≤ 4 mm da túnica. As 14
  pregas nascem apertadas na borda de baixo do couro e abrem nos 60 mm seguintes.
- **Escapulário da frente:** estreita de 270 para 245 mm sob o cinto, com 3 pregas verticais,
  e volta à largura em 80 mm.
- **Escapulário das costas:** passa por cima do cinto. O colisor de trás ganha a faixa do couro.
- **Braçadeira:** sombra de contato de 4 mm na pele. Não aperta a faixa de linho.

## 6. Triângulos
**A malha de hoje tem 11 949.** Passou do alvo do papel (9 000, na tabela), e o personagem todo cabe
no limite: 95 176 de 100 000.

| Conjunto | Alvo no papel |
|---|---|
| Ombreiras: placas 2 300, moldura 660, rebites 600, correias e colchete 540 | 4 100 |
| Cinto: faixa 500, fivela, chapa, passadores e biqueira 800, argolas e presilhas 850, rebites 250 | 2 400 |
| Braçadeira | 1 400 |
| Reserva | 1 100 |

Rebites com ~20 triângulos. Apague as faces de dentro das placas que nunca aparecem e o cinto
sob o painel das costas. Furos, sulcos, poros e rachaduras vão na textura.

## 7. Conferência
1. `silhueta.png`: quina do acrômio e dois degraus nos dois ombros, sem espinho; capuz solto.
2. Largura entre ombreiras ≤ 0,60 m; vão da placa 3 à mozeta ≤ 2 mm.
3. Mozeta furando placa: 0 vértices, em T-pose, `pose_apresentacao`, `idle-loop`, `cast` e
   `rig_teste`.
4. Braço a 90°: as telhas deslizam sem abrir fresta e sem tocar o capuz (≥ 10 mm).
5. Do lado de fora do cinto nada flutua: cada prop toca a sua argola.
6. Veias visíveis em três lugares: mão, janela e acima da braçadeira.
7. A 4 m separam-se lã, osso, ferro, couro e corda.

## Ordem de trabalho
1. Modelador: `cinto_couro` (o anel é a base das argolas) e o pano reagindo (seção 5).
2. Props: placas, argolas e braçadeira; depois tinteiro, crânio, livro e corrente nas argolas.
3. Modelador: `ombreira_correias`, sobre a mozeta já assentada.
4. Materiais: `couro`, `ferro__negro` e `osso__placa`.
5. Animador: `sec_ombro_*` e a posição nova de `sec_corrente_1` e `sec_cranio_1`.
