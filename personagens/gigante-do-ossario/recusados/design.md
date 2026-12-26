# Gigante do Ossário: desenho

O que o Venâncio ergue por 12 s com a suprema **Ossário de pé**, no lugar de três lacaios. Contrato em [`design.json`](design.json).
Frente = -Y, esquerda dele = +X, alturas em metros. 30 quadros por segundo; segundo = (q - 1) / 30. Tela a 52°, 17 mm por pixel. **Números de papel:** nada foi modelado.
O que está marcado (novo) é invenção deste desenho.

## Conceito visual
**É um arco que anda.** Dois pilares, uma verga por cima, e um vão no meio por onde se vê o chão. Não tem cabeça, braços nem costelas: é um pedaço de parede de ossário que se pôs de pé.
O Venâncio é copista. Quando chama muitos de uma vez não faz um homem: **arruma**. Fêmures com fêmures, crânios em fiada, como livros na estante. São ossos de quem ficou
pelo chão, misturados, sem nome que os separe. Os quarenta e um irmãos dele não estão aqui: esses têm cova e nome.

**O nicho vazio.** No meio da fiada de crânios falta um. O buraco está aceso. Todos os que ele chama têm um nome; este tem o lugar do nome (novo).

## Silhueta
- **Forma base:** um portal torto, de 3,50 de alto e 2,97 de largo no chão. Pilares grossos, pés redondos, verga pesada.
- **O que o torna único:** o **vão**. 1,06 livres por 2,50 de alto. Os lacaios e o Venâncio passam por baixo dele.
- **Torto de propósito:** o canto direito da verga está por acabar, 0,25 mais baixo, com quatro fêmures espetados. A verga pende 0,20 para a frente.
- **De que foge:** o gigante de ossos habitual é um homem curvado, de costelas, crânio grande e punhos. Nada disso aqui.

| Vista a 52° | Tamanho | O que se lê |
|---|---|---|
| Inteiro, de frente | 175 × ~168 px (o Venâncio tem ~64 de alto) | portal |
| Verga, de cima | 147 × 76 | esteira de ossos claros, a parte mais clara |
| **Vão** | 62 × ~85 | chão escuro emoldurado |
| Pés | 56 px de diâmetro cada | duas rodas raiadas |
| Crânio | 9 × 10, olhos de 2 | fiada de pontos; só a frente os tem |
| Nicho aceso | 14 × 9 | um ponto frio no meio: é a frente dele |

**Ponto fraco: de lado perde o vão** e vira uma torre de 47 a 56 px de largo. O passo, com os pés 1,05 um à frente do outro, reabre parte dele. Pedido ao jogo: ao pisar, que ele
nunca pare exatamente de lado para a câmera (sobra de 25°).

## Corpo, parte por parte
| Parte | Medida (m) | Feita de |
|---|---|---|
| **Verga** | 2,50 × 0,90, de z 2,50 a 3,50 no meio e 3,30 nas pontas; por baixo, arco com cantos de raio 0,30 | miolo escuro coberto de ossos |
| **Cobertura** | 36 ossos compridos deitados da frente para trás, 0,42 a 0,48, em duas camadas, pontas desiguais de 20 a 60 mm | fêmures e tíbias, os mais claros |
| **Fiada** | 10 crânios na frente, 5 de cada lado do nicho, e 3 em cada topo lateral; centro a z 2,95 | tamanho **real**: 145 mm de largo, 185 de fundo, sem mandíbula |
| **Nicho** | 0,24 de largo × 0,26 de alto × 0,16 de fundo, no meio | vazio, aceso no fundo |
| **Costas da verga** | 16 topos de fêmur redondos, sem crânios | é assim que se distinguem as costas |
| **Pilar, alto** (coxa) | 0,64 de grosso, z 1,05 a 2,50 | fêmures deitados em raio, **topos para fora**: botões redondos de 48 mm em fiadas |
| **Junta de baixo** (joelho) | gargalo de 0,34 a z 1,05 | miolo e um anel de luz; bordas a 45° para poder dobrar |
| **Pilar, baixo** (canela) | 0,56 a 0,62, z 0,36 a 1,00 | o mesmo, com terra |
| **Pé** | roda de Ø 0,95 × 0,36, centro a x 1,01 | nove ossos compridos em raio, quatro omoplatas por cima, terra seca |
| **Batentes** | duas meias-portas de 1,08 em duas folhas de 0,54; três ossos ao alto cada, a z 1,15, 1,45 e 1,75 | recolhidos num rebaixo de 60 mm na face de dentro dos pilares |

- **Nada os ata.** Sem corda, sem ligamento, sem carne. Estão empilhados, e a luz fria está nas frestas. Por isso, quando acaba, cai como pilha e não como corpo.
- **Respeito:** ossos limpos de terra e velhos. **Todos os crânios de adulto e do mesmo tamanho**, com dentes; nenhum pequeno, nenhum partido por golpe, nenhuma boca aberta a gritar.
- **Frestas de luz:** um anel em cada anca e em cada joelho, 20 mm em repouso, 60 quando a junta abre. Com o nicho, são a única luz.

**Batentes são o que serve às três variações:**
| Variação | O que usa |
|---|---|
| **Que abraça** | passa por cima do inimigo e fecha: o esquerdo pela frente, o direito por trás. Preso debaixo do arco |
| **Que desaba** | cai para a frente, inteiro, como parede |
| **Da porta** | fecha os dois e fica parado: é uma porta |

## Paleta e superfícies
| Chave | Cor | Rugosidade | Uso | Relevo |
|---|---|---|---|---|
| `osso_claro` | #CBBE9C | 0,70 | cobertura, crânios, batentes | o osso do lacaio: poros nas pontas, riscos ao comprido |
| `osso_velho` | #9C8F72 | 0,80 | pilares, costas | topos redondos com esponja escura |
| `terra` | #4A4034 | 0,95 | pés, canelas até z 0,70, cavidades | crosta seca, a rarear para cima |
| `miolo` | #2B2723 | 0,90 | entre os ossos, órbitas, nicho | quase preto: separa osso de osso |
| `luz_dos_mortos` | #3DFFC4 | 0,40, emissão 3,0 | nicho e quatro anéis | 5,0 ao pisar |

**Valor:** claro em cima, escuro em baixo (0,52, 0,28 e 0,05 em luminância linear). O chão do jogo anda em 0,03 a 0,05: os pés levam a beira dos raios em `osso_claro`, senão somem-se.
Um material e uma textura: 2048 na cheia, 1024 na leve. **Um desenho só.** O osso repete-se: fêmur, tíbia e crânio são três recortes usados muitas vezes.

## Triângulos
| Parte | Cheia | Leve |
|---|---|---|
| Miolo da verga e arco | 1 400 | 500 |
| Crânios, 16 | 4 480 | 1 440 |
| Cobertura, 36 ossos | 2 160 | 650 |
| Ossos soltos, 4 molhos | 1 000 | 240 |
| Costas da verga | 960 | 0, pintadas |
| Coxas, 2 | 4 360 | 1 700 |
| Canelas, 2 | 2 400 | 900 |
| Pés, 2 | 3 000 | 1 200 |
| Batentes, 2 | 2 400 | 900 |
| Frestas e nicho | 600 | 200 |
| **Soma** | **22 760** de 25 000 | **7 730** |

Ele toma o lugar de três lacaios, que são 10 956 na leve e três desenhos: a cena fica **mais leve** com ele. Topos de fêmur só são geometria onde fazem contorno; no meio dos pilares são relevo pintado.

## Esqueleto
**Não aproveita o Mixamo.** Não há coluna, cabeça, braços nem mãos, e as pernas saem das pontas de uma viga: nenhuma ação dele serviria. Vinte ossos próprios, todos com giro e sem escala.
Cada bloco é **rígido num osso só**: sem pesos misturados, nada estica.

| Osso | Pai | Cabeça (m) | Gira | Leva |
|---|---|---|---|---|
| `root` | | (0; 0; 0) | não | |
| `pelvis` | `root` | (0; 0; 2,95) | tudo, e move-se | meio da verga, nicho |
| `verga_E`, `verga_D` | `pelvis` | (±0,42; 0; 2,95) | ±6°; 90° ao desabar | pontas da verga |
| `coxa_E`, `coxa_D` | `pelvis` | (±0,93; 0; 2,62) | X ±30°, Y ±10° | pilar de z 1,85 a 2,50 |
| `fiada_E`, `fiada_D` | `coxa_*` | (±0,93; 0; 1,85) | ±4°; solta ao desfazer | pilar de z 1,05 a 1,85 |
| `canela_E`, `canela_D` | `fiada_*` | (±0,93; 0; 1,05) | X 0 a 40° | canela |
| `pe_E`, `pe_D` | `canela_*` | (±0,98; 0; 0,36) | ±30° | pé |
| `batente_E1` | `fiada_E` | (0,60; -0,26; 1,45) | Z 0 a 90° | folha presa ao pilar, dobrada para trás |
| `batente_E2` | `batente_E1` | (0,60; 0,28; 1,45) | Z 0 a 180° | segunda folha, dobrada sobre a primeira |
| `batente_D1`, `batente_D2` | iguais, do outro lado | (-0,60; 0,26; 1,45), (-0,60; -0,28; 1,45) | iguais | fecha por trás |
| `solto_1` a `solto_4` | `pelvis` | no alto da verga | mola pequena, ±8° | molhos da cobertura; o canto por acabar |

- Extensão das coxas: a verga **balança para o lado** até 8° e é isso que levanta o pé; a coxa sozinha não chega.
- Faces de junta entre blocos: fechadas e pintadas com `miolo`, porque se veem quando se desfaz.
- IK dos pés só no trabalho; o `.glb` leva giro puro. Sombra e colisão: **duas cápsulas de Ø 0,95 e nada no vão.**

## Ações
Ele anda como quem leva um armário: balança, ergue um pé, espera, deixa cair. **Andar e pisar têm o mesmo compasso**, com o baque em 0,70 e 2,20 s. O jogo passa de um para o outro sem perder a conta do 1,5 s.

| Ação | Quadros | Dura (s) | Repete | Efeito (s) | O que acontece |
|---|---|---|---|---|---|
| `spawn` | 49 | 1,60 | não | **1,40**, primeira pisada | 0 a 0,30 o chão racha em luz; a verga rompe a terra e sobe com os pilares atrás; estalos em 0,10, 0,40, 0,62, 0,78, 0,90, 0,99 e 1,06; ergue o pé direito e bate |
| `idle-loop` | 121 | 4,00 | sim | | peso de um pilar para o outro, 2°; um osso solto acomoda-se |
| `walk-loop` | 91 | 3,00 | sim | **0,70 (E) e 2,20 (D)** | 0,70 m/s, passo de 1,05 m, no lugar |
| `stomp-loop` | 91 | 3,00 | sim | **0,70 (E) e 2,20 (D)** | sem sair do sítio: sobe 0,10 a 0,35, **aguenta no alto até 0,62**, cai até 0,70 |
| `hit` | 16 | 0,50 | não, somada | | só a verga: 3° e poeira. Não interrompe a pisada |
| `death` (desfazer-se) | 76 | 2,50 | não | **0,95**, baque | nicho apaga até 0,25; a verga parte em três; pilares abrem; tudo parado em 1,60, monte de 2,6 × 1,6 × 0,55; desce na terra até 2,50 |
| `embrace` | 151 | 5,00 | não | **0,55**, prende | passo sobre o inimigo; batentes fecham de 0,35 a 0,60; segura 4 s, até 4,55; abre |
| `collapse` | 55 | 1,80 | não | **1,05**, baque | recua 6° até 0,55; cai inteiro para a frente; toma o lugar da `death` |
| `gate_close` | 25 | 0,80 | não | **0,60** | bate os dois pés e fecha os batentes |
| `gate-loop` | 121 | 4,00 | sim | | porta fechada; só a luz respira |

- As quatro últimas são das variações e podem ficar para depois. **As seis primeiras são o mínimo.**
- **Pé no alto:** 0,40 m; 0,26 vêm do balanço da verga e 0,14 da coxa a 25°, com a canela a prumo. É o aviso para quem foge: 0,27 s parado no alto, mais 0,25 de subida.
- **Conta dos 12 s:** `spawn` bate em 1,40; entra-se nas voltas em **0,90 s da ação**, para o baque seguinte cair em 2,90. São oito pisadas; a última em 11,90. A `death` começa em 12,00.
- `ult_ossuary` do dono dura 0,90 s: o gigante começa a nascer no segundo do efeito dela.
- **`collapse` alcança 3,5 m com o corpo.** Os 6 m do livro saem do resto: a verga desliza até ~4,6 e o jogo leva poeira e lascas até 6.

**Do jogo, não do modelo:** anel de poeira cor de pedra com 3 m de raio (353 px de largo), tremor de tela por pisada, sombra a crescer no `spawn`, som. A luz verde-água não faz o anel: o dano é do peso.

## Como o modelador confere
1. Contorno preto a 64 px por homem: **o vão tem de se ver** de frente e a ±45°.
2. Um lacaio e o Venâncio, com o báculo a 2,15 m, passam pelo vão parado: 0,35 de folga em cima.
3. `walk-loop` e `stomp-loop`: coxa contra verga e canela contra coxa sem atravessar mais de 10 mm; batente dobrado sempre no rebaixo.
4. Pé no chão a recuar 0,70 m/s, erro até 5 mm.
5. `death`: nenhum bloco com face aberta à vista.
6. Em cinza, a verga separa-se da pedra clara do ossário: a linha escura do `miolo` tem de lhe ficar à volta.

**Essencial:** vão, fiada com nicho, cobertura clara, pés redondos. **Pode simplificar:** topos do meio dos pilares, costas, omoplatas. **Não incluir:** cabeça, mãos, costelas em volta do vão, sangue, pano, corda, armas.

## Arriscado
1. **De lado perde a ideia.** Ver silhueta. Fazer primeiro um boneco de caixas e olhar oito direções.
2. **Tapa quem está atrás:** são 168 px de alto. O vão ajuda; se não chegar, o jogo que o deixe pontilhado.
3. **A anca:** pilar de 0,64 a girar 25° sob a verga. A verga tem de ser oca 0,20 por baixo, com a beira a esconder.
4. **Batente em duas folhas** num rebaixo de 60 mm: ossos de 45 a 50, uma folha encaixada nos intervalos da outra, não por cima.
5. **Os crânios repetem-se:** dois modelos e três giros, ou parece papel de parede.

**Decidido pelo Diretor (2026-12-24):** desenho aprovado. Antes do modelo, um boneco de caixas visto de oito direções. As ações `embrace`, `collapse`, `gate_close` e `gate-loop` ficam para depois.

## Fontes
Só li resumos de busca (24/12/2026). Não abri páginas nem vi imagens.
| O quê | Fonte | O que ficou |
|---|---|---|
| Paredes e pilares de ossos: fêmures deitados a formar arcos e colunas, vãos cheios com ossos de topo, fiadas de crânios | [Capela dos Ossos, Évora](https://en.wikipedia.org/wiki/Capela_dos_Ossos), bem posterior a 1350 | o desenho todo |
| Pirâmides de ossos arrumados por um monge | [Ossário de Sedlec](https://atlasobscura.com/places/sedlec-ossuary) | quem arruma é um monge |
| Gigante de ossos habitual: curvado, musculado, punhos | [miniatura à venda](https://makerworld.com/en/models/3535728), [OpenGameArt](https://opengameart.org/content/bone-golem); ligação da primeira aproximada | do que fugir |
| Prender o inimigo numa jaula feita dos próprios ossos já existe em jogo de mesa | [Paizo](https://paizo.com/paizo/blog/v5748dyo5lhd9), ligação aproximada | a técnica; a forma de porta é nossa |
| De cima, ombros e pegada valem mais que rosto | [GameTyrant](https://gametyrant.com/news/why-great-video-game-monsters-are-recognizable-at-a-glance) | sem rosto; pés grandes |

**Sem fonte:** ossário em arco no Portugal de 1350.
