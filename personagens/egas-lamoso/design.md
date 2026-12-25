# Egas Lamoso, "o Fiel" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção** a partir dos modelos prontos: o Modelador mede o corpo pronto e mantém as
folgas. Números de tela são calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.

## Conceito visual
**"O fiel da balança."** Um homem direito como uma agulha, dentro de um muro de lã cor de vinho que vai até o chão. Na mão, a vara que
mede e pesa, com a pedra pendurada no alto. Tudo nele está a prumo, menos a pedra, que mente.

## 1. Silhueta e leitura
- **Forma base: retângulo em pé.** Ombros de 640, barra de 820, sem cinto, sem cintura: um bloco só, do pescoço ao chão.
- **Elemento marcante:** o arco claro de estanho sobre o vinho e, ao lado, uma **pedra redonda pendurada** numa vara riscada.
- **Proporção:** 1,88 m, ~7,9 cabeças. Ombro a ombro 490, sem roupa.
- **Assimetria:** vara e pedra à direita; mão esquerda na corrente.

**"Chefe" escrito na forma**, que se lê até em cinza e sem a cor:
1. É a **maior mancha** do mapa: ~48 × 71 px, contra 41 × 56 da Dórdia.
2. É o único **homem de roupa até o chão**: não se veem as pernas, e por isso parece que não anda, está posto.
3. É o único com **metal de ombro a ombro**.
4. O golpe grande tem uma forma que ninguém tem: uma pedra a rodar na ponta de uma corrente.
5. Quando chama, faz um **T de 2,05 m** acima da cabeça.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Garnacha inteira | 48 × 71 px | 75 × 111 px | clarear a crista; nunca encurtar |
| Fita clara da barra e das mangas | 1 a 2 px | 3 px | alargar até 40 |
| Arco da corrente | 27 × 19 px, elo de 2,6 px | 42 × 30 px | elo até 52 |
| Medalha | 6 × 5 px | 9 × 8 px | até Ø 115 |
| Vara | 74 × 2,6 px | 116 × 4 px | alargar as riscas, não a vara |
| Riscas largas | uma a cada 7 px | a cada 11 px | até 50 de altura |
| Pedra | 11 × 10 px | 17 × 16 px | até Ø 210 |

**Valores** (luminância linear; chão 0,03 a 0,05): estanho 0,48; forro 0,44; pele 0,29; pedra 0,26 (fundo raspado 0,53); cabelo 0,23; madeira 0,14; vinho **0,11**, crista 0,19,
vale 0,03; cota 0,10. O vinho é o mais escuro possível que ainda sai do chão: quem o recorta é a **fita clara do forro**, na barra e nas mangas.

### Os quatro novos, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Soeiro**, 1,85 m | **meia-lua de um lado só** e disco escuro de Ø 380 | couro cru claro, sobre cinza de pedra | vara lisa e clara de 2,35 m **encostada no ombro**, inclinada para trás, com pano tijolo na ponta alta |
| **Dórdia**, 1,60 m | **sino claro fechado**, com fenda escura; asas de 1,25 m quando chama | linho cru | **nenhuma**: duas mãos abertas e um ponto amarelo |
| **Egas**, 1,88 m | **retângulo até o chão**, 48 × 71 px, com um arco de estanho | vinho #93455A, com fita clara | haste grossa de 2,05 m, riscada de claro, **em pé ao lado, com pedra redonda pendurada** e ferro no chão |
| **Senhorinha**, 1,70 m | **triângulo claro** com um ponto branco no meio, saia azul embaixo | palha, sobre azul gasto | vara de 1,85 m, escura e nodosa, **a prumo à frente do corpo**, sem pano |

### Por que não se confunde com os outros, nem em cinza
| | Egas | Quem poderia confundir | O que separa |
|---|---|---|---|
| Roupa até o chão | retângulo, borda clara | Guiomar: sino de 0,86 na barra, tampa e chaves | ombro mais largo, sem cintura; vara no alto |
| Vermelho | vinho, puxado ao roxo, 344° | Constança e Estêvão: ruivo #8F4A30, 16° | ele não tem avental nem velo, e vai ao chão |
| Peso pendurado | bola de pedra, corrente de 170 | Pero: pau comprido preso por couro, camisa clara, curvado | redondo contra comprido; direito contra curvo |
| Vara a prumo, vulto comprido | riscada, pedra parda, sem luz | Venâncio: cajado com crânio aceso, capuz, violeta e verde-água | cabeça descoberta, arco de metal, nenhum brilho |
| Dupla de luta | o bloco alto | Domingos: baixo e largo, avental de couro | altura e comprimento; a cinta de ferro da pedra é obra dele |

## 2. Corpo
- 53 anos, pesado e direito: barriga firme, peito fundo, pescoço grosso. Nunca se curva; quando ouve, baixa só os olhos.
- **Rosto simples:** comprido e cheio, nariz direito, sobrancelha pesada, barba **aparada em linha reta**, 12 de comprimento. Assimetrias: sobrancelha direita mais alta, boca mais
  fechada à esquerda.
- **Cabelo grisalho claro**, penteado para trás até a nuca, 45 de comprimento, sem risca. Não é calvo: de cima, calva lê como tonsura de frade.
- **Pele** de quem trabalha à sombra: mais lisa que a dos camponeses; faces coradas. Mãos limpas.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | **Sapatos altos** | sola 8, corpo 3 / 6 | pretos, até z 160, bico arredondado. Só o bico aparece, e só no passo | — |
| 2 | **Cota** | 3 / 8 | cinza-escura; à vista só o antebraço justo, com cinco botões de estanho Ø 12, e a gola | — |
| 3 | **Garnacha** | 5 com o forro / 14 | a peça principal; ver abaixo | pela cabeça |
| 4 | **Corrente de ofício** | 5 | ver abaixo | pousada nos ombros |

**Sem cinto, sem bolsa, sem correia.** Nada corta o pano, e nada pode ficar longe dele.

### A garnacha (a peça principal)
- Lã fina e pisoada, cor de vinho, **forrada de pele de cordeiro**. **~4,2 kg (calculado)**: cai a prumo, balança pouco e tarde. É a roupa mais cara do mapa.
- **Ombros:** 640 de beira a beira, quase horizontais, 10° de queda. A largura vem da cabeça da manga, em pano dobrado, **75 além do ombro** de cada lado. Não é ombreira de armadura:
  a beira é redonda, de raio 25.
- **Mangas abertas:** cada uma é uma folha que cai do ombro até **z 1010**, 320 de largo, **aberta na frente de alto a baixo**. O antebraço sai pela abertura; a folha fica pendurada
  atrás do braço, e quando ele o ergue abre-se como cortina e mostra o forro.
- **Corpo e saia numa peça:** o pano cai do peito e das costas, sem costura na cintura. Largura 560 no peito, 640 no quadril, **820 na barra**; fundo 700 na barra. Roda de ~2,4 m.
- **Barra:** z **40** na frente e **30** dos lados e atrás. De pé, quase toca; **nunca entra no chão**.
- **Pregas:** doze, largas, em cano. Quatro na frente e quatro atrás nascem no peito e nas omoplatas; duas de cada lado, debaixo do braço. Fundo de 50 na barra, 8 no peito. Lã pesada não
  faz prega miúda.
- **Fita de forro:** o cordeiro dobra para fora 30 na barra e 35 na boca das mangas, em rolo macio de 12. **É ela que desenha o retângulo contra o chão.**
- **Avesso** à vista: cordeiro curto e claro nas mangas; na saia, vinho escuro #4A2430, para as pernas sumirem.

### A corrente de ofício
- **Quinze elos chatos de estanho**, 74 × 44 × 5, cantos redondos, ligados por argolas de Ø 18. **~1,3 kg (calculado).**
- Pousa na nuca (z ~1530), passa pelos ombros em **x ±210** e desce em arco até a medalha, em **z 1250**.
- **Medalha** Ø 100 × 6, com aro e uma balança de dois pratos em relevo de 2. Sem letra, sem escudo, sem santo.
- **Assentar:** afunda a garnacha 3 por baixo de cada elo, em 8 de borda macia. Vão de **0 a 4**, medido nas dez ações, incluindo ombro e nuca.
- Entre os elos o pano aparece: 15 manchas claras, não uma fita.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da cota, 22 acima da garnacha: fundo de 45, entra até 30, pele escondida recuada 6, pesos da pele.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia, leve e `_mixamo.fbx`.

## 4. A balança que lê como vara
`s` = distância a partir da ponta de ferro.
| Parte | Medida |
|---|---|
| **Total** | **2050**, reta: a única linha perfeitamente direita do mapa |
| **Haste** | castanho oleado, oitavada, **44** entre faces, igual de alto a baixo |
| **Ponta de ferro** | s 0 a 190: alvado de 110 e espigão quadrado de 80, com ponta romba de 6 |
| **Riscas largas** | anel claro de **40** a cada 200, de s 400 a 1800: oito |
| **Riscas finas** | 6 de altura a cada 40, entre as largas; só de perto |
| **Cabeça de ferro** | s 1860 a 2050: luva de 190, com olhal, e um **braço de 150** que sai dela em s 1930 |
| **Corrente** | cinco elos de ferro, 40 × 24, arame de 6; **170** do braço ao alto da pedra |
| **Pedra** | granito, redonda e achatada: **Ø 190 × 130**, com argola chumbada no alto |
| **Fundo raspado** | face plana de Ø 110, **mais clara**, com riscos de cinzel paralelos |
| **Cinta de ferro** | 34 × 5, à volta do meio, com três cravos Ø 14: mão do Domingos |

- **Peso:** a pedra devia ter meia arroba, ~7,3 kg; raspada, tem **~6,7**. Haste e ferragem ~3,6. Total ~10,3 kg (calculado). Pesa: nada nela muda de direção em menos de 4 quadros.
- **O braço de 150 existe para a pedra não bater na vara:** sobram 33 entre as duas. Aponta para a frente dele na pose parada.
- **Prumo:** do pivô ao centro da pedra, 235. Balanço de **~0,97 s, 29 quadros** (calculado). Depois de um golpe para em três idas, cada uma com metade da anterior.
- **Lê como vara primeiro:** por isso não tem prato nem gancho de carga à vista. O que diz "balança" é a pedra, as riscas e o gesto de a erguer deitada.
- **Não é maça de guerra:** pedra lisa, sem bico, corrente curta.

**Mãos** (centro da palma):
| Ação | Direita | Esquerda |
|---|---|---|
| parado, andar, correr, `order` | s 1150 | — |
| `attack` | 900 | 400 |
| `attack_2` | 1250 | 850 |
| `alert` | 1200 | na medalha |
| `call_group` | 1400 | 800 |

**Eixos:** `sec_arma` com origem na palma direita parada (s 1150), +Z para a cabeça de ferro; `sec_pedra_1` na ponta do braço, -Z a descer pela corrente; `sec_pedra_2` na argola da pedra.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `vinho` | #93455A | **dominante**: garnacha | autoridade; o único pano tingido fundo |
| `forro` | #C2B08C | fita da barra e das mangas; dentro das mangas | está quente quando os outros têm frio |
| `estanho` | #B9B8B2 | **acento**: corrente e medalha; riscas em `estanho__risca`; botões | o ofício; metal que imita prata |
| `madeira` | #8A6238 | haste | |
| `pedra` | #8E8C86 | pedra; fundo em `pedra__raspada` | a mentira |
| `ferro` | #5C5955 | ponta, cabeça, corrente, cinta | |
| `cota` | #5B5651 | antebraço e gola; sapatos em `cota__sapato` | |
| `pele` | #B98A72 | corpo | |
| `cabelo` | #8B847B | cabelo, barba, sobrancelha | |
| `olhos` | #4A4238 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã da garnacha | #93455A | #B0647A | #4B202E | 0,88 | 0 | pano pisoado: trama de 1,0 quase coberta por pelo curto deitado; ombro e peito 6% mais claros; roçado da corrente 0,78 | `pano`, fio menor, com `caban` |
| Pó da barra | #9E7A74 | #B08E86 | — | 0,96 | 0 | dente irregular de 20 a 60, logo acima da fita | `poeira` |
| Avesso da saia | #4A2430 | — | — | 0,95 | 0 | liso | `pano` |
| Cordeiro do forro | #C2B08C | #D6C6A4 | #83734F | 0,97 | 0 | caracol curto de 6 a 10; fita da barra suja, #A08F6E | `la_aberta`, parâmetros novos |
| Estanho | #B9B8B2 | #D5D4CE | #6E6D69 | 0,40; quina **0,26**; vale 0,62 | **0,95** | batido, manchas de 8; sujo escuro no rebaixo; medalha polida do polegar, 0,24, à esquerda | `metal(riscos)`, cor nova |
| Riscas | #C6C2B4 | — | — | 0,46 | 0,9 | embutidas 0,5, com fio escuro em volta | `metal(riscos)` |
| Haste | #8A6238 | #A67A4B | #553A1E | 0,52; pega **0,34** | 0 | veio fino; oleada; oito faces nítidas, quina mais clara | `madeira` |
| Ferro | #5C5955 | #8D8A85 | #2F2D2B | 0,55; ponta 0,30 | 0,95 | martelado; ponta clara de bater no chão; ferrugem parda #5E4636 só nos vales, 5% | `metal(martelo)` |
| Granito | #8E8C86 | #A8A6A0 | #5B5A56 | 0,86 | 0 | grão de 2 a 4, três tons; lustro 0,60 na volta de cima, das mãos | por código, **novo** |
| Granito raspado | #C3C0B6 | #D3D0C7 | #97948B | 0,95 | 0 | riscos de cinzel de 3 a cada 9, todos na mesma direção; borda viva | por código, **novo** |
| Lã da cota | #5B5651 | #736D67 | #322F2C | 0,92 | 0 | sarja fina de 1,2 | `pano` |
| Couro do sapato | #3E3530 | #5E524A | #231D1A | 0,45 | 0 | engraxado; bico limpo, sola com pó | `couro` |
| Pele | #B98A72 | #CBA18A | #935F4C | 0,58 | 0 | face corada #B5786A; barba #8B847B a 60% | `pele_base`, `mao`, `rosto` |
| Cabelo | #8B847B | #B3ACA2 | #4B4640 | 0,62 | 0 | riscas do pente, brancas nas têmporas | `cabelo` |

**A garnacha é um terço do modelo.** Se parecer plástico, faltam: o pelo deitado que muda o tom conforme a prega, o fundo da prega até #4B202E **na cor**, e o pó da barra. **O estanho só
parece metal com ambiente claro e escuro**; se ficar cinza de tinta, mexa na luz do render e no sujo do vale, não na cor. O vinho fica entre 338° e 350° no render: mais quente vira ruivo
dos Gil, mais frio vira violeta do Venâncio.

## 6. Pose parada: posto no meio do largo
Pés afastados 260, peso nos dois, tronco a prumo, queixo nivelado. **A vara em pé ao lado direito, com o ferro no chão**; a pedra pende à frente dela, à altura dos olhos. A mão esquerda
segura a corrente, dois dedos acima da medalha.

| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±210, 0, 1514) | estimado |
| Ferro no chão (s 0) | (-420, -170, 0) | 40 fora da barra |
| Direção da vara | (-0,08; 0; 0,997) | cai 4,6° para fora, para a cabeça ficar livre |
| Palma direita (s 1150) | (-512, -170, 1146) | a ~505 do ombro: 77% do alcance de 655 |
| Alto da vara | (-584, -170, 2044) | |
| Ponta do braço de ferro | (-574, -320, 1924) | |
| Centro da pedra | (-574, -320, 1689) | a 480 ou mais da cabeça |
| Palma esquerda | (85, -205, 1300) | a ~320 do ombro; não tapa a medalha |

Ocupa **1,0 m** de lado e 0,80 de fundo. Nada passa de 420 à frente dele.

## 7. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Vara e pedra |
|---|---|---|---|---|
| `idle-loop` | 120 | 3,97 | quase imóvel; do 50 ao 78 **endireita a medalha** com dois dedos e olha para ela | a pedra roda 5° na corrente |
| `walk-loop` | 36 | 1,17 | passo de 440, cabeça nivelada; anda como quem abre caminho | levada em pé, ferro a 60 do chão; pedra ±12°, atrasa 4 quadros |
| `run-loop` | 24 | 0,77 | **não corre: apressa-se.** Passo de 680, tronco a prumo, a esquerda ergue um palmo da saia | vara inclinada 15° para a frente; pedra até 30° |
| `attack` | 44 | 1,43 | **mede:** ver abaixo | |
| `attack_2` | 66 | 2,17 | **pesa:** ver abaixo | |
| `hit` | 18 | 0,57 | não recua, mas acusa a pancada: ver abaixo | o ferro fica no chão; a vara inclina; a pedra chega atrasada |
| `alert` | 38 | 1,23 | ver abaixo | |
| `order` | 58 | 1,90 | ver abaixo | |
| `call_group` | 46 | 1,50 | ver abaixo | |
| `death` | 84 | 2,77 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **0,75 m/s** a andar, **1,77 m/s** a correr. É de propósito: os outros é que chegam.

### `hit`: não recua, mas a pancada vê-se de cima (corpo no máximo no 4 e 5 = 0,10 a 0,13 s)
Números de 25/12/2026, para a câmera do jogo (42°, 11 mm por píxel); os de antes (20 nos joelhos, 15° no peito) não se liam.
| Quadros | O que acontece | Quanto |
|---|---|---|
| 1–4 | o peito é atirado para trás e para a direita dele, contra a vara; o punho esquerdo salta da medalha | cabeça **240**; bacia 100 para trás e 70 para a direita; peito vira 23° e deita 19°; mão esquerda 265 |
| 1–4 | a vara inclina-se com ele, sobre o ferro cravado | 14° do prumo (parada, 5°); o alto da vara anda 360 |
| 4–5 | **a pose forte** | o contorno muda 42% de frente, 32% de lado e 36% de costas |
| 6–9 | o peso cai para a frente e para os joelhos; o punho volta ao peito | peito 20° para a frente; bacia 60 abaixo |
| 10–18 | aguenta, endireita-se e volta à pose do quadro 1 do `idle-loop` | |

Pés e ferro não saem do sítio. Por quadro: bacia até 55, joelhos até 40, cabeça até 135.

### `attack`: a estocada de quem mede (acerto no 20 = 0,63 s)
O jogo pediu 0,65 s, que cai entre o 20 (0,633) e o 21 (0,667). O ferro toca no 20 e o dano vale do 20 ao 22.
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–6 | ergue o ferro do chão; os olhos medem o alvo de cima a baixo | |
| 5–13 | a vara deita, com o ferro para a frente e a pedra para trás; a mão direita corre a s 900, a esquerda agarra em 400; o tronco abre 30° para a direita | no 13: ferro a (-110, -720, 1300) |
| 14–15 | **segura**: é o aviso | |
| 16–20 | passo de 240 com o pé esquerdo, bacia 200 à frente; **estocada reta** | no 20: ferro **(-60, -1000, 1380)**; esquerda (-164, -618, 1324); direita (-294, -140, 1254) |
| 21–24 | trava com o braço quase reto; **a pedra, que ficou para trás, chega e puxa-o** 30 | cabeça da vara em (-560, 840, 1110) |
| 25–44 | recolhe; o ferro volta ao chão no 38, com som | |

Janela de dano 20 a 22; cancelável do 28. O tronco nunca se inclina mais de 8°. A vara passa a 40 ou mais da ilharga.

### `attack_2`: a pedra em arco largo (acerto no 31 = 1,00 s)
**O golpe grande.** Mais lento, varre da direita para a esquerda uma meia-lua de 1,3 m de raio.
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–8 | ergue a vara; as mãos correm para perto da pedra: direita 1250, esquerda 850 | |
| 9–20 | gira 45° para a direita, sem pressa; a pedra vai para trás dele e **sobe na corrente** | no 20: esquerda (40, -380, 1080); direita (-208, -100, 1220); cabeça da vara a (-630, 376, 1458) |
| 19–22 | **segura**, com a pedra a subir: é o aviso, 0,13 s, mais o recuo todo à vista | |
| 23–31 | desenrola quadril, tronco e braços; a pedra vem atrasada 20° e **alinha com a vara no 31** | esquerda (290, -20, 1008); direita (170, -380, 1132); **pedra (-104, -1203, 1416)**, face a ~1,11 m |
| 32–42 | não consegue parar: a pedra passa, leva-o 60° para a esquerda e enrola 90° na corrente | |
| 36–58 | **aberto**: a pedra oscila três vezes, 70°, 35° e 15°; ele procura o prumo com um pé | |
| 59–66 | ferro no chão, a prumo | |

Janela de dano 28 a 34; **aberto do 36 ao 58** (0,73 s); cancelável só do 58. O ferro, atrás, passa entre z 700 e 1000, a 0,9 m dele, da frente-esquerda para trás: é a arma inteira que limpa o espaço. As duas folhas de manga
abrem no 31 e mostram o forro.

### `alert`: vi-te, e já te pesei (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez; o resto não. 5–13: a direita estende-se e **inclina a vara 30° para o inimigo, com a pedra pendurada à altura da cara dele**; a esquerda fecha-se na medalha.
No 13: direita (-450, -380, 1350), ferro (-450, 220, 311), pedra (-450, -895, 1747). A pedra vai e vem 20°. Segura até o 24; o ferro bate no chão no 34.

### `order`: bate o ferro e aponta
| Quadros | O que acontece |
|---|---|
| 1–8 | ergue a vara 250, a prumo |
| **10** | **bate o ferro no chão, uma vez só** (som). A pedra salta e a garnacha treme na barra |
| 12–21 | endireita a medalha com a esquerda, sem pressa |
| 22–34 | a vara deita sobre a mão direita, com a pedra de contrapeso atrás, e **o ferro aponta o alvo. A ordem vale no 34 (1,10 s)** |
| 34–44 | segura, braço estendido: palma (-300, -480, 1330) |
| 45–58 | volta; ferro no chão no 54 |

Aberto do 12 ao 44. Do 30 ao 46 ocupa 2,3 m de fundo.
Soeiro bate duas vezes, ergue o pano e aponta; Egas bate uma, arruma a medalha e aponta. Não se confundem.

### `call_group`: a balança erguida
| Quadros | O que acontece |
|---|---|
| 1–8 | a esquerda agarra a vara em s 800; ela sai do chão e começa a deitar |
| 9–20 | **ergue-a deitada, de lado a lado, acima da cabeça:** palmas em (±300, -60, 1950), ferro a x 1100, pedra pendurada a x -830. As mangas abrem até o forro |
| **20** | **o chamado vale (0,63 s).** A vara para na horizontal |
| 20–32 | segura. A pedra puxa: a vara inclina 6° para a direita e **ele endireita-a à força** |
| 33–46 | desce; ferro no chão no 43 |

Aberto do 9 ao 32. Ocupa **2,1 m** de lado do 14 ao 38. É o quadro que diz "balança".

### `death`: perde o fiel
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe tira-lhe o prumo; segura-se na vara com as duas mãos |
| 9–30 | **oscila como a agulha:** 6° para a esquerda no 14, 9° para a direita no 21, 4° para a esquerda no 27 |
| 28–42 | larga a vara; o ferro escorrega 380 para a frente e ela cai para a frente e para a direita; **a pedra bate no chão no 40**, a vara no 42; tudo para no 54, com o fundo raspado virado para cima |
| 31–60 | os joelhos cedem no 36 e ele tomba para a **direita, inteiro**, como um muro: anca no 47, cotovelo no 51, ombro no 54, **a cabeça por último, no 60** |
| 50–72 | roda 35° para as costas; **a garnacha desce em volta dele** e deita dos dois lados |
| 58–70 | a mão esquerda procura a medalha, endireita-a e fica |
| 76–84 | tudo parado do 76 em diante |

**Repouso:** sobre o lado direito, meio de costas, joelhos a 30° e 45°. Ponto mais alto, o ombro esquerdo, em z até 430 (estimado). A 52°: um retângulo vinho deitado, com borda clara, arco de
estanho e a face clara da pedra ao lado. Nenhum dos outros termina sobre o lado direito com roupa inteira aberta. Sem sangue. Ocupa 1,9 × 0,95 m; com a vara, até 2,2 × 2,0.
**Volumes rígidos ao deitar:** nas costas só há elos chatos de 5: até 10 dentro do corpo, 0 dentro do chão. A vara e a pedra já estão no chão antes dele, a 250 ou mais.

## 8. A saia comprida: não varrer o chão
| | Andar | Correr |
|---|---|---|
| Passo | **440**: o bico chega a 410 do eixo; a barra está a 350. Empurra ~60: `FE` e `FD` abrem 4° | **680**: o bico chega a 530 e empurra ~180: abrem 11° |
| Coxa à frente | até 15° | até 23° |
| Joelho atrás | até 28° | até 45° |
| A bacia desce, desde a T-pose | até 18 | até 22 |
| **Barra** | **entre z 5 e 60, sempre** | **entre z 5 e 110, sempre** |

- **Regra dura: nos três ciclos nenhum ponto da barra passa de z 5 para baixo.** Se passar, sobe a bacia; se não chegar, encurta o passo. Não se corta a roupa.
- Anime as pernas primeiro para dentro desses limites, depois calcule a saia com `comum/saia.py` (`ciclo`, duas voltas ou mais). `atrito` a ~15 nos ciclos: a barra vive perto do chão e senão
  cola, como na Guiomar.
- Nos golpes a bacia desce até 60: aí a barra pousa e dobra; até 5 dentro do chão, só em trânsito.
- Perna fora: **0** em tudo o que é ciclo e em repouso.

## 9. Ossos extras e encaixes
**Doze** além dos 52, no limite de 64:
- `sec_arma` (mão direita), `sec_pedra_1` (corrente, filho dele), `sec_pedra_2` (pedra, filho de `sec_pedra_1`);
- `sec_medalha` (filho de `Spine2`): o arco da frente da corrente de ofício, do x ±150 para dentro. O resto segue o pano;
- `sec_manga_E` e `sec_manga_D` (filhos de `LeftArm` e `RightArm`): as folhas das mangas, a prumo;
- **garnacha, seis:** `sec_garnacha_FE` e `FD` seguem as coxas; **`sec_garnacha_F` no meio da frente e `sec_garnacha_T` no meio das costas** só obedecem ao peso; **`sec_garnacha_FF` e `TT`** saem
  deles, a meio da altura, e vão até a barra.

**Por que dois ossos em cada meio:** a saia tem 960 de alto. Com um só, o pano entre as pernas desce como tábua; com dois, dobra no joelho e deita. A da Catarina, sem coluna do meio, ficou
126 a 158 no ar.
- `comum/saia.py` já aceita: `cima` = FE, FD, F, T; `baixo` = FF, TT. Nome que acaba em F ou T conta metade para cada perna.
- Pesos: faixa do meio com 130 de largura e troca de 90 para cada lado; nos lados, `UpLeg` até 40%.
- As mangas não entram nesse cálculo: use `pendurado.pendular`, com o tronco como obstáculo.
- **Metas da morte:** perna fora 0 em repouso, até 25 em trânsito; pano sem corpo por baixo até 30 do chão, meio incluído; pano dentro do chão até 10.

**Encaixes para troca:** cabeça (livre), peito (corrente de ofício), braços, pernas, pés, arma (vara, corrente e pedra juntas). Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos, cabelo, barba | `corpo.Corpo`, `cabeca`, `olhos`, `mao_antebraco`; `mechas.calota`, `sobrancelhas` | cabelo para trás |
| Garnacha, corpo e saia | `roupa.casca_pano`, `Saia`, `malha_saia`, `beirada_virada`; a saia até o chão da Guiomar | sem cintura; ombro largo |
| **Mangas em folha** | `avental.folha`, `pesos_de` | corte aberto e forro |
| Pesos da saia | `saia_perna.pesos`, com a coluna do meio **comum aos quatro novos** | segundo andar no meio |
| Cota, sapatos, gola | `roupa.manga`, `calcado`; `cabeca_pano.Gola` | — |
| **Corrente de ofício** | `avental.assentar` para o caminho; a argola de chaves da Guiomar | elos chatos, medalha |
| **Vara e pedra** | `estudio/props_base.py`; `pendurado.pendular`; os dois ossos em cadeia do mangual do Pero | tudo |
| Queda | `pouso.cabeca`, `deita`, `braco` | — |
| Forro, atlas, exportação | `avesso`, `atlas`, `montar`, `gerar` | — |

Não servem aqui: avental, lenço, touca, chapéu, cinto, rolo de manga, saia de baixo.

## 11. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Quinze elos, medalha, cinco elos da corrente, cinta da pedra, folhas das mangas, fita do forro | malha | malha simples; elos em 8 a 12 triângulos; fita em cor na barra |
| Faces da haste, face raspada da pedra, braço de ferro | malha | haste com 6 lados |
| Riscas, cravos, botões, balança da medalha | relevo e cor; botões em malha | cor |
| Riscos de cinzel, grão do granito, caracol do forro | relevo e cor | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Balança que de longe lê como vara de medir | haste reta com oito riscas claras e ferro no chão; pedra de Ø 190 no alto; deitada no `call_group` | cabeça e braço da romana |
| Pedra raspada por baixo, cintada pelo Domingos | face plana clara com riscos de cinzel; cinta e três cravos. Vê-se no `attack_2` e fica virada para cima na `death` | peso redondo |
| Garnacha cor de vinho, ombros largos, mangas abertas | 640 de ombro, folhas abertas, até o chão, fita de cordeiro | veste comprida e forrada de oficial |
| Corrente de ofício com medalha | quinze elos, arco de 27 × 19 px | |
| Endireita a medalha antes de castigar | `idle-loop`, `alert`, `order` e `death` | |
| Não corre | passo de 440 e 680; ferro no chão | |

## Orçamento
Cheia: **17 600** de 18 000. Leve: **4 520** de 5 000. Por peça no `design.json`. O que sobrar vai para as pregas e a barra.

## Notas para o Modelador
**Essencial, nesta ordem:** retângulo até o chão com ombro de 640; pedra redonda solta da vara; arco de estanho assentado; fita clara da barra; riscas largas; mangas abertas.
**Pode simplificar:** sapatos, cota debaixo da garnacha (só antebraço e gola), dentro da saia.
**Não incluir:** chapéu, cinto, bolsa, espada, capa, brasão, cruz, letra ou número nas riscas, prato de balança, bico na pedra, ouro, calva.
**Corpo:** 490 de ombro a ombro **antes** de vestir, e barriga: a garnacha não pode cair num corpo magro.
**T-pose:** a vara fica deitada ao longo de Y, à altura da mão, com a pedra a prumo; as folhas das mangas pendem do braço. A sola soma 8.
