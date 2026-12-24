# Pero Anes, "o Moinha" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (18 por pixel a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"Um gancho que ainda segura."** Sessenta colheitas dobraram-no para a frente; a cabeça continua erguida. A touca atada sob o queixo é o pano
com que fecha a boca à noite. Na mão, um pau que cai sozinho: ele não tem força, tem compasso.

## 1. Silhueta e leitura
- **Forma base: gancho.** Pernas curtas e tortas, costas compridas quase deitadas, cabeça na ponta, à frente dos pés.
- **Elemento marcante:** um lombo claro de linho, com a touca redonda na frente, e uma vara de cuja ponta **pende um pau grosso**.
- **Proporção:** 1,60 m em T-pose, ~7,2 cabeças; **~1,47 m na pose**. Ossudo: pulso, cotovelo e joelho mais largos que o membro.
- **Assimetria:** ponta do mangual à frente-esquerda; alecrim no ombro esquerdo; nó da touca à esquerda do queixo; remendo do joelho
  esquerdo de outra cor; pé direito mais virado para fora.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Costas claras, da nuca à barra | 23 × 30 px | 36 × 47 px | curvar mais 4° em `Spine1`; nunca alargar a camisa |
| Touca, mais clara, na frente das costas | 11 px | 17 px | sombra da gola 10% mais escura |
| Pírtigo pendurado | 3 × 25 px | 4 × 39 px | clarear a crista; Ø até 52 |
| Cabo | ~40 px × 2 px | ~62 px × 3 px | |
| Remendo do joelho | 8 × 5 px | 13 × 8 px | mais contraste de cor, não de tamanho |

**Valores** (luminância linear; chão 0,03 a 0,05): touca 0,56; linho gasto 0,40; cabelo 0,36; pele 0,30; cabo 0,26; alecrim 0,19; remendo 0,17;
calça 0,15; pírtigo 0,12; couro 0,07. A touca fica 10% abaixo da cor prevista no grupo, para a Maria continuar a mais clara.

### Por que não se confunde com os cinco já desenhados, nem em cinza
| | Pero | Quem poderia confundir | O que separa |
|---|---|---|---|
| Massa clara | **oval comprido de trás para a frente**, com a cabeça fora do centro, adiante | Maria: folha clara **em pé**, de frente; Estêvão: bloco claro em cima dos ombros, cabeça escura no meio | a dele é a única mancha clara deitada; a cabeça dele não está sobre os pés |
| Touca | **clara**, cobre a orelha, fita no queixo | Domingos: escura, justa, orelha de fora, sem fita | cor e contorno opostos |
| Costas | linho sem nada em cima | Domingos: Y escuro e braço nu | manga larga, nenhuma correia |
| Pernas | calça larga com cordão, até o chão, tortas | Constança e Maria: saia; Estêvão: bota e perna aberta | dois gomos por perna, joelhos para fora |
| Ferramenta | **quebra em ângulo** na ponta | Maria: disco; Martim: três dentes; todos rígidos | é a única que se dobra e balança |
| Pai e filho | baixo, curvo, claro, sem aba | Martim: comprido, disco de palha, tronco médio | o mesmo rosto, tudo o mais ao contrário |

## 2. Corpo
- 65 anos. Peito fundo, ombro estreito, antebraço seco de tendão, mão grande e nodosa. Pele fina, veia nas costas da mão.
- **Rosto simples, o do Martim daqui a vinte e cinco anos:** nariz longo de ponta caída, olho cinza de pálpebra pesada, bochecha funda, boca murcha. Mal
  barbeado: pontas brancas só na cor. **Sobrancelha branca, grossa e desgrenhada**: é a única coisa que cresce nele. Assimetrias: pálpebra esquerda
  mais caída, nariz 3 para a direita.
- **Cabelo** branco: 12 à mostra na testa e um tufo em cada têmpora, sob a borda da touca.
- **Pele** curtida e seca, com manchas de sol. Rugosidade 0,60 a 0,68: velho brilha menos.
- **Joelhos tortos** (para fora) são do corpo, em alvo de malha leve, e da pose. **A corcunda é toda de pose.**

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Calça larga** | 2,5 / 18; joelho 22 | sobra em cima e embaixo; barra em z 105, com duas rugas sobre o sapato | amarrada na cintura, escondida |
| 2 | **Cordões de joelho** | 8 | logo abaixo de cada joelho: apertam a calça e fazem **dois gomos por perna**; nó por fora, pontas de 60 | nó |
| 3 | **Dois remendos** | 2 | joelho esquerdo, 170 × 150, **do pano da túnica do Martim**; canela direita, por fora, 130 × 110, calça mais escura. Ponto em cruz | costura |
| 4 | **Sapatos** | sola 6, corpo 2,5 / 6 | cano 75, calcanhar gasto e esmagado, 6 mais baixo por fora | tira com nó |
| 5 | **Camisa larga** | 2 / ver abaixo | a roupa principal | por cima da cabeça; cordão na gola; **sem cinto** |
| 6 | **Alecrim seco** | 90 × 28 | no alto do ombro esquerdo, onde a camisa vira da frente para cima, com a ponta 40 para fora do contorno | dois pontos de linha crua |
| 7 | **Touca atada** | 2,5 / 4 | duas metades com costura no meio; **cobre a orelha**; beirada de 16; fita de 34 que passa sob o queixo | nó à esquerda do queixo, pontas de 110 e 80 |

**O alecrim sobe do peito para a curva do ombro:** curvado, o peito dele olha para o chão, e a 52° o raminho sumiria. Continua "no peito" de frente.

### A camisa que aguenta a corcunda (a peça principal)
A camisa pende: das costas curvas cai a prumo atrás; do peito cai a prumo na frente, longe da barriga. Na pose, de perfil, vê-se um vão entre ela e
a barriga. **Larga, mas de pano pesado, sem inchar.**

- **Tamanho:** 500 de largura no tronco, 540 na barra, z 610. Barra com beirada de 12 e aberturas de 110 dos dois lados. Costas inteiras, sem costura
  no meio; franzido de 16 pregas curtas sob a gola.
- **Manga** larga, comprida, **empurrada** até o meio do antebraço, com cinco rugas fundas e a boca aberta. Não é rolo: rolo é do Estêvão, da Maria e do
  Domingos.
- **Curva da pose:** quadril 6°, `Spine` 14°, `Spine1` 18°, `Spine2` 14° para a frente; pescoço e cabeça voltam 40°. O contorno das costas estica ~25%
  (calculado); a barriga encolhe outro tanto.

**Como preparar a malha para não abrir nem furar:**
1. **Desenhe a camisa na metade da curva** (23° no tronco), não em T-pose, e leve-a de volta com `corpo.desfazer`. Assim o erro se reparte: um pouco de
   sobra em pé, um pouco de esticado curvado.
2. **Linhas de malha a cada 30 a 35**, de z 860 à nuca, em toda a volta: 14 na cheia, 8 na leve. É onde a camisa dobra.
3. **Pesos largos:** a passagem entre `Hips`, `Spine`, `Spine1` e `Spine2` ocupa 120 de altura cada, e o peso não muda mais de 35% de uma linha para a
   seguinte. Os da pele, crus, fazem degrau nas costas.
4. **Folga nas costas** 22 em T-pose, para sobrar 8 ou mais na pose. Três ondas rasas entre as escápulas (z 1080 a 1220, 10 de fundo) guardam o pano que a
   curva vai pedir: na pose elas quase somem.
5. **Três dobras na frente** (z 930, 1005, 1080; 16 de fundo), já com o vinco no lugar: ao curvar, fecham como fole em vez de se cruzarem.
6. **Pele do tronco não existe** sob a camisa; na dúvida de fresta, forro escuro (`comum/avesso.py`) na gola, nas mangas e na barra.
7. **Prova** em quatro curvas: 0°, 46°, 58° (golpe) e 65° (morte), com a cabeça a 40° para cada lado. Costas com 6 ou mais de folga, nenhuma aresta da
   frente cruzando outra, nenhum triângulo com o dobro do comprimento original.

**Gola:** `cabeca_pano.Gola`, com fundo de 45 e a pele recuada 6. O caso difícil é outro: tronco para a frente e **cabeça para cima**. Na nuca a gola fecha
contra a touca: deixe 20 ou mais entre as duas na pose. Na frente o pescoço estica: ali o fundo desce 55.

## 4. Mangual
Duas madeiras e um couro. ~1,9 kg (calculado), quase metade no pau que bate. `s` = distância a partir do pé do cabo.
| Parte | Medida |
|---|---|
| **Cabo** | 1500; Ø 32 na pega, 30 na ponta; reto, com curva natural de 8; pé arredondado e liso |
| **Capuz do cabo** | couro cru de 90 vestido na ponta, atado em duas voltas numa ranhura; termina em alça de 24 |
| **Elo** | tira de couro torcida em anel de 78 × 28, secção de 7: passa pelas duas alças |
| **Capuz do pírtigo** | 85, igual, com alça de 24 |
| **Pírtigo** | 720; azinho; Ø 42 em cima, **Ø 48** a dois terços, 44 na ponta; lascas nos 200 finais; face batida um pouco chata |
| **Vão entre as madeiras** | 90 com o elo esticado |

**Mãos** (centro da palma, a partir do pé): parado, andar e correr, direita **330** e esquerda **700**; golpe, a esquerda recua para 600. A direita é a de
`sec_arma` e não corre, a não ser na morte.

**Não vira arma de guerra:** sem corrente, sem prego, sem ferro. Madeira, couro e desgaste.

### Os ossos do mangual
| Osso | Pai | Pivô | O que leva |
|---|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | palma direita (s 330); +Z para a ponta | cabo, capuz e alça do cabo |
| `sec_elo` | `sec_arma` | dentro da alça do cabo, em z local **1182** | o elo de couro |
| `sec_pirtigo` | `sec_elo` | dentro da alça do pírtigo, **66** adiante | capuz do pírtigo e pírtigo; a madeira começa 12 depois do pivô e acaba a 732 |

- Peças rígidas, 100% em cada osso: os elos se atravessam uns 4 dentro das alças, escondido. Não misture pesos: o couro viraria borracha.
- **Limites:** `sec_elo` até 75° do cabo e `sec_pirtigo` até 75° do elo, em qualquer direção. Somados, 150°: o pau **nunca se fecha sobre a mão**. Sem
  torção além de 60°.
- Em T-pose fica tudo em linha, ao longo de -Y, na altura da mão.

### Como o pau balança
Pendurado, ele é um pêndulo com período de **~1,5 s, ou 44 quadros** (calculado para esse peso e tamanho). Tudo sai daí: não é mola solta.
- **Gravar, não inventar:** calcule `sec_elo` e `sec_pirtigo` como dois corpos rígidos pendurados na ponta do cabo já animado, 8 passos por quadro ou mais,
  com atrito no couro (perde ~15% por balanço). Nos ciclos, rode quatro voltas e grave a última.
- **Barreiras** no cálculo: chão em z 0 (o eixo do pau para a 24), cápsulas de cabeça (raio 130), tronco (190, com a camisa), pernas (100) e o próprio cabo
  (45 entre eixos). Folga mínima na conta final: 40 à cabeça e ao corpo, 0 ao chão, 0 ao cabo.
- **Sinal de peso:** quando o cabo para, o pau **continua**; quando o cabo arranca, o pau **fica**.

| Ação | Ponta do cabo | O pau |
|---|---|---|
| `idle-loop` | parada, com 12 de respiração | dois balanços de ±3° em 90 quadros |
| `walk-loop` | sobe e desce 20 | um balanço por ciclo, até ±9°, **8 a 10 quadros atrás** do passo |
| `run-loop` | 210 mais alta | até ±14°, quase ao contrário do cabo |
| `attack` | ver abaixo | sobe arrastado, passa por cima 2 quadros depois da mão, cai sozinho |
| `hit` | sacode 60 e depois **vai atrás do pau** | um só balanço, até 12°; a ponta do cabo segue o pau e o trava, como se para um pêndulo com a mão |
| `alert` | desce até a ponta do pau tocar o chão | duas pancadas leves, com salto de 25 |
| `death` | ver abaixo | bate no cabo, depois no chão; rola um quarto de volta e para |

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `linho` | #B8A987 | dominante: camisa, cordões | pano de sessenta colheitas |
| `calca` | #7C6A50 | secundária: calça | |
| `touca` | #CFC4A9 | touca e fita | o pano que fecha a boca |
| `barro` | #8F6B47 | remendo do joelho | a túnica do filho |
| `madeira` | #A98457 | cabo; pírtigo em `madeira__pirtigo`, mais escuro | |
| `couro` | #6A4429 | sapatos; elo e capuzes em `couro__cru` | |
| `alecrim` | #7F7A5B | acento: raminho seco | os que estão no adro |
| `pele` | #B98A70 | corpo | |
| `cabelo` | #A9A296 | cabelo, sobrancelha | |
| `olhos` | #6B665C | olhos | os do filho |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Linho gasto | #B8A987 | #CABD9E | #7F7257 | 0,91; costas **0,84** | 0 | fio irregular de 1,6, com nós; liso e mais claro #C4B797 nas costas e nos cotovelos; avesso #75694F | `linho`, com `hessian_230` |
| Linho da touca | #CFC4A9 | #DDD3BB | #978B70 | 0,90 | 0 | mais fino, 1,1; costura no meio; suor #BDAF90 na testa; fita puída no queixo | `linho` |
| Lã da calça | #7C6A50 | #93805F | #483B2A | 0,95 | 0 | trama aberta; brilho nenhum; poeira nos 90 da barra | `la_aberta` |
| Remendo do joelho | #8F6B47 | #A27E58 | #573E28 | 0,96 | 0 | sarja de 1,8, a mesma do Martim; ponto em cruz cru | `pano`, `cruz` |
| Remendo da canela | #5F513D | #75654E | #382E21 | 0,95 | 0 | lã mais grossa | `la_aberta` |
| Cabo | #A98457 | #BE9A6C | #6F5234 | 0,76; pega **0,40** | 0 | veio ao longo; pegas #7F5F3B em s 230 a 430 e 600 a 800, quase enceradas | `madeira` |
| Pírtigo | #7A5A38 | #977348 | #483320 | 0,58; face batida **0,38** | 0 | veio fechado; amassados rasos; lascas claras #A98760 na ponta | `madeira`, parâmetros novos |
| Couro cru do elo | #8A6A46 | #A8855C | #4E3822 | 0,72; onde roça **0,45** | 0 | duro, torcido, riscado; amarra escura | `couro` |
| Couro do sapato | #6A4429 | #8E6540 | #3C2415 | 0,62; quina 0,44 | 0 | calcanhar esmagado; bico raspado | `couro`, com `fabric_leather_02` |
| Alecrim seco | #7F7A5B | #A19B79 | #4B4632 | 0,85 | 0 | agulhas enroladas; talo #6B5138; umas pontas caídas | por código, **novo** |
| Pele | #B98A70 | #C99F87 | #965F4B | 0,64 | 0 | ruga de testa, olho e pescoço; mancha #9A6E55; veia na mão; barba #C9C2B6 a 35% | `pele_base`, `mao`, `rosto` |
| Cabelo | #A9A296 | #C4BEB3 | #6F695F | 0,72 | 0 | fio grosso, seco | `cabelo` |

**Sem metal.** O contraste vem de linho gasto, lã, madeira encerada, madeira batida, couro cru e planta seca. A camisa é a maior área lisa: se
parecer massa de modelar, o que falta é a trama e o fundo escuro das dobras, não sujeira.

## 6. Pose parada
Pés a 300, pontas 20° para fora, **joelhos dobrados a 18° e abertos**; quadril 60 atrás dos pés; tronco 46° à frente do quadril; queixo erguido, olhando
reto. O cabo sai de trás da anca direita, passa na frente e sobe de leve para a frente-esquerda. Da ponta, a prumo, pende o pau.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros, na pose | (±160, -190, ~1150) | calculado pela curva |
| Palma direita (s 330) | (-250, -190, 850) | a ~315 do ombro |
| Palma esquerda (s 700) | (-65, -505, 906) | a ~455 do ombro; **alcance estimado de 545** |
| Pé do cabo (s 0) | (-415, 90, 800) | por fora da camisa: 40 ou mais |
| Ponta do cabo (s 1500) | (336, -1187, 1026) | |
| Pírtigo | de z 936 a **z 216**, a prumo sob a ponta | nunca toca o chão parado |
| Alto da touca | z ~1475, y -275 | cabeça ~300 acima do cabo |

Largura de **0,78 m**, fundo de 1,3. O pau fica 0,9 m à frente dos pés: é a cancela dele.

## 7. Ações
30 quadros por segundo. Largura total em `walk-loop` e `run-loop`: **até 1,1 m**.
| Ação | Quadros | Corpo | Pegada |
|---|---|---|---|
| `idle-loop` | 90 | a respiração mexe as costas; a cabeça vai devagar de um lado ao outro, contando; o peso troca de pé | parada |
| `walk-loop` | 40 | passo curto e chato, bamboleio para fora no joelho torto; tronco quase não sobe; a cabeça fica nivelada | (-255, -170, 850) e (-125, -510, 913); ponta do cabo em z ~1050. Largura **0,65 m** |
| `run-loop` | 24 | trote apressado, quase sem voo; cotovelos colados; a camisa bate atrás | (-255, -170, 860) e (-125, -496, 978); ponta em z ~1235. Largura **0,65 m** |
| `attack` | 62 | ver abaixo | |
| `hit` | 22 | a curva aumenta 10°, um joelho cede, um pé atrás; a cabeça baixa e volta a erguer-se, teimosa | |
| `alert` | 74 | a esquerda larga e **toca no alecrim** (12–28); a boca mexe, um nome; volta ao cabo e marca o compasso: ponta do pau no chão no 40 e no 52; olha para a direita, onde está o filho (56–66) | direita em s 330, com o pé do cabo preso sob o braço |
| `death` | 80 | ver abaixo | |

### `attack`: deixa cair e recua um passo

> **O que vale agora:** `attack` e `alert` são de combate e foram refeitos. Tempos e quadros finais em `animacao.md`; os abaixo são o plano inicial.
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–8 | **avança** meio passo (220, pé esquerdo) e leva a ponta do cabo para a direita; o tronco gira 25°; o pau atrasa e abre para fora | direita (-260, -130, 830); esquerda (-245, -417, 859), s 620; ponta do cabo (-200, -1290, 947) |
| 9–14 | **sobe:** as costas endireitam 12°; a ponta faz um arco pela direita; o pau vem arrastado, por fora | direita (-170, -400, 900); esquerda (-152, -666, 1155); ponta do cabo **(-112, -1242, 1707)** |
| 15 | as mãos param; o pau passa por cima, inclinado para a direita dele | mais alto: ~2,4 m, a 0,7 m ou mais da cabeça |
| 16–17 | a mão só acompanha: **o pau cai**. Acerto no **17**, com ele na horizontal | direita (-130, -430, 790); esquerda (-103, -698, 772), s 600; ponta do cabo (-13, -1591, 710); meio do pau a **~2,0 m, z ~710** |
| 18–19 | segue de peso e a **ponta bate no chão**: um tranco nas mãos, os ombros afundam 20 | ponta do pau em z 24, a ~2,0 m |
| 20–25 | salta 120, depois 35 | |
| 21–36 | **recua um passo**, dois pés, no compasso; o pau vem arrastando a ponta e levanta | volta ao lugar de partida |
| 30–62 | a ponta do pau sai do chão no ~30; ele ergue o cabo devagar até o parado, e a ponta do cabo vai atrás do pau para o travar: um balanço só, que chega a ±3° | |

Dano de 16 a 18. Cancelável do 42. A ponta do pau percorre mais de 4 m entre o 9 e o 19, em arco por cima: nenhum outro golpe do grupo tem esse
desenho. A largura do arco a 52° vem de o plano dele estar **inclinado 30° para a direita**: reto de cima para baixo, viraria um risco.
**Emenda:** o pau precisa chegar ao 62 no mesmo ângulo e velocidade do quadro 1 do parado. Um balanço dura 44 quadros: não cabe deixá-lo morrer sozinho.
Quem o trava é o caminho da ponta do cabo entre o 40 e o 62; ajuste esse caminho, não corte.

### `death`: senta-se, como em fim de malha, e deita
| Quadros | O que acontece |
|---|---|
| 1–7 | leva o golpe; tenta o passo atrás de sempre, e o pé não responde |
| 8–15 | põe o cabo de pé, com a ponta para cima, à direita: vira bengala. A direita corre de s 330 para 900, a esquerda para 1050. O pau volta e **bate no cabo** no 15: um estalo só |
| 16–32 | desce agarrado ao cabo, mão abaixo de mão; joelhos abrem; **senta no chão** no 32, com peso: as costas da camisa chegam 3 quadros depois |
| 33–48 | larga. O cabo cai para a frente, ao lado da perna direita: bate no 46, o pau no 48, rola um quarto de volta e para no 55 |
| 35–50 | as pernas escorregam, meio abertas; a mão esquerda sobe ao alecrim (42); o queixo desce ao peito. Um instante parece dormido na vigília |
| 51–65 | o tronco **escorrega para a esquerda**, longe do mangual: a mão esquerda desce ao chão e não segura (54), cotovelo no 57, ombro no 61; a cabeça deita sobre o braço, **com a touca no chão**, no 65 |
| 60–70 | os joelhos acompanham e tombam para a esquerda, dobrados a ~50°, um sobre o outro; o braço direito cai à frente da barriga (67) |
| 71–80 | a camisa e as pontas da fita assentam até o 73; **tudo parado** |

**Repouso:** deitado sobre o lado e o braço esquerdos, costas ainda em curva. Ponto mais alto, o ombro ou a anca direita, em z **até 400** (estimado). A 52°
lê-se um corpo: oval claro de linho no chão, touca clara numa ponta, calça escura na outra. O alecrim fica **por cima do ombro de baixo**, virado para a
frente, à vista; se o braço o esconder, avance o ombro direito menos.

Sem sangue. Martim, o filho, tomba depressa de dentro da dobra; o pai escorrega devagar, sentado, e quase se deita por vontade. As duas mortes acabam do
mesmo lado e são parentes, não iguais: joelho dele a 50°, do Martim a 85°. Ocupa ~1,3 × 0,8 m; com o mangual, até 2,3 × 1,5.

## 8. Ossos extras e encaixes
**Oito** além dos 52 (o teto): `sec_arma`, `sec_elo`, `sec_pirtigo`; `sec_camisa_FE`, `sec_camisa_FD`, `sec_camisa_TE`, `sec_camisa_TD` (pivô em z 850, até a
barra); `sec_touca` (as duas pontas da fita, filho de `Head`).
- O alecrim não tem osso: usa os pesos da camisa no ponto em que está costurado.
- **Barra da camisa:** um osso por perna, na frente e atrás, como na túnica do Martim. Em `comum/saia.py`, os quatro em `cima` e nada em `baixo`: todos recebem
  giro, posição e escala (0,4 a 1,3). As aberturas de 110 dos lados deixam a frente e as costas irem cada uma para o seu lado quando ele senta.
- Pesos: até z 880, quadril; daí à barra, o quadrante; a frente acompanha a coxa em ~60%, menos que na túnica, porque é larga e tem de **pender**.
- **Morte:** sentado (32 a 50), a frente cai no colo e afunda entre as coxas e as costas deitam no chão. Quando o tronco escorrega, `FD` e `TD` escorrem por
  cima da anca; `FE` e `TE` ficam por baixo. Perna fora do pano 0 em repouso e até 25 em trânsito; pano no chão até 10; sem movimento do 73 em diante.

**Encaixes para troca:** cabeça (touca), peito (camisa e alecrim), braços, pernas, pés, arma (os três ossos do mangual saem juntos).

## 9. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` ou dos prontos | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco` | alvos e rosto; é o do Martim envelhecido |
| **Camisa** | `roupa.casca_pano`, `manga`, `Saia`; `corpo.desfazer` | desenhada em meia curva, pesos largos, ondas e fole. É a maior peça nova |
| Gola | `cabeca_pano.Gola` | fundo de 55 na frente |
| **Touca** | `cabeca_pano.justo`, feita para a touca do Domingos | borda que cobre a orelha; fita sob o queixo |
| Fita e nó da touca | `avental.fita_pano`, `no_pano`, `queda_de_ponta`, feitas para o lenço da Maria | nó menor, de duas voltas |
| Calça | `roupa.calca` | larga, dois gomos |
| Cordões de joelho | `avental.assentar`, `correia`; `roupa.no` | — |
| Remendos | `roupa.remendo`, `pintura.cruz` | um usa o pano do Martim |
| Sapatos | `roupa.calcado` | calcanhar esmagado |
| Sobrancelha, cabelo | `mechas.sobrancelhas`, `plantar` | grossa, em mechas |
| **Mangual** | `estudio/props_base.py`; dois ossos em cadeia, como na tenaz do Domingos | três peças em três ossos |
| **Balanço do pau** | — | cálculo de dois corpos com barreiras; `comum/saia.py` é de pano e não serve |
| **Alecrim** | `mechas.plantar` como base das agulhas | peça nova |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

## 10. Onde cada detalhe é feito
Só está no design o que alguém vai fazer. Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Fole da frente, ondas das costas, aberturas da barra, rugas da manga, dois gomos da calça, fita e nó da touca, elo e alças | malha | malha simples; elo com 4 lados |
| Franzido da gola, remendos, cordões, agulhas do alecrim, sobrancelha | malha | relevo; alecrim com 5 tufos |
| Costura da touca, ponto em cruz, amarra dos capuzes, lascas do pírtigo | relevo e cor | cor |
| Rugas do rosto, veias, barba branca, brilho das pegas | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Curvado, cabeça erguida, joelhos tortos | gancho: tronco a 46°, cabeça de volta a 0°, joelhos abertos | baralho de formas: só ele é horizontal |
| Camisa larga, calça remendada, touca atada | camisa sem cinto preparada para a curva; dois remendos; fita sob o queixo | touca de duas peças, usada por camponeses e mantida pelos velhos |
| Alecrim no peito | raminho seco na curva do ombro esquerdo | alecrim em enterros e lembrança dos mortos |
| Balança, deixa cair, recua | arco por cima, acerto no 17, passo atrás no 21 | malha do centeio em Trás-os-Montes, pancadas no compasso |

## Orçamento
Cheia: **17 390** de 18 000. Leve: **4 680** de 5 000. Por peça no `design.json`. O que sobrar vai para as linhas das costas da camisa.

## Notas para o Modelador
**Essencial, nesta ordem:** camisa que se curva sem defeito; cabeça erguida com a touca atada; calça de dois gomos com o remendo; mangual com o elo de
verdade; alecrim que sai do contorno.
**Pode simplificar:** cabelo, interior dos capuzes de couro, camisa sob a manga.
**Não incluir:** cinto, bolsa, barba comprida, bengala, corrente, prego no pau, terço, cruz no peito, corcunda esculpida na malha, rasgão.
**Comece pela prova:** antes de detalhar, faça a camisa lisa e rode as quatro curvas da seção 3. Se falhar ali, nada depois conserta.
**T-pose:** ele fica ereto, com sobra de pano nas costas e na frente. É o esperado.

## Histórico de correções
- **2026-12-23, pedido do Diretor:** a `death` terminava sentado, e visto de cima parecia vivo. Agora ele senta, escorrega para a esquerda e deita sobre o
  braço, com a touca no chão, em até 400 de altura e nos mesmos 80 quadros. Mudaram as seções 7 e 8 e, no `design.json`, `acoes.death` e o `porque` de
  `sec_camisa_FE`.
- O cálculo do balanço (seção 4) fica com o Animador.
