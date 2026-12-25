# Venâncio Cardo: armas novas, mão esquerda e linha Da Cova

Três armas, três objetos da mão esquerda e cinco peças de corpo. Corpo, hábito, livro e ações não mudam. Para máquina:
[`design-armas-novas.json`](design-armas-novas.json).
Convenções do `../kits.md`: frente = -Y, esquerda dele = +X, medidas em mm, alturas do corpo em m. Nas compridas, z a partir da ponteira. **Nas curtas, z 0 é o meio
da pega** (o ponto z 1156 das compridas). **Números de papel:** nada foi modelado nem renderizado. Tela a 52°, 17 mm por pixel. O que está marcado (novo) é invenção deste desenho.

## 0. O que vale para tudo
- **Um modelo por peça.** Os seis níveis são só cor, material e luz, na mesma malha e no mesmo recorte de textura.
- **Cores dos níveis:** as do `../kits.json`. Entram cinco novas, só do nível 1: `ferro_velho` #6F6A64, `ferro_limpo` #A8A29A, `castanho_cru` #9A7A50, `couro_cru` #B58E5E, `corda_clara` #B7A57C.
- **Verde-água** só na mão esquerda (luz dos mortos, igual nos seis níveis) e nas runas do nível 5. O nível 6 acende em violeta.
- **Arma e mão esquerda somam-se.** Pelo livro, só a arma de uma mão leva objeto na esquerda. Assim a curta e o objeto **dividem o teto da arma** (leve 3 950, cheia 14 000), e o
  oitavo desenho fica para o objeto. O limite de 30 000 e 8 desenhos não se mexe.
- **Osso novo: um só**, `sec_matraca_1`. Entra no esqueleto (92), sem tocar nos 91. Nas ações que não o conhecem fica no descanso, que é a matraca fechada.

| Nome do arquivo | |
|---|---|
| armas | `arma_gadanha_t<n>`, `arma_matraca_t<n>`, `arma_raspadeira_t<n>` |
| mão esquerda | `esquerda_rolo_t<n>`, `esquerda_candeia_t<n>`, `esquerda_relicario_t<n>` |
| Da Cova | `<encaixe>_t<n>c`: `c` é a terceira família, como `b` é a Do Claustro |

---

## 1. Gadanha de feno
**Contorno: um "7" enorme, vazio.** Uma linha a prumo e uma linha deitada de 0,9 m por cima da cabeça dele. Nenhuma outra arma dele sai para um lado só.

**Por que é dele.** É a do feno da cerca do mosteiro. Quem segava era um dos quarenta e um; no São João de 1349, o primeiro depois da peste, já não havia quem o fizesse, e a erva tapou as covas. Ele nunca segou:
pegou nela para limpar a erva e poder ler onde estava cada um (novo). Um copista a abrir espaço entre as linhas. Pega-lhe como se pega um cajado, porque é o que sabe.

### Como não vira a foice da Morte
| A dos filmes | Esta |
|---|---|
| lâmina em meia-lua, caída sobre a mão, em gancho | lâmina **comprida e quase direita**: 0,90 m com só 110 de flecha, a sair a **100°** do cabo |
| cabo liso e reto | **duas pegas de madeira** a sair do cabo, a 500 uma da outra; cabo torto com nós |
| lâmina presa por magia | espigão, **argola e cunha** à vista, atados com corda |
| ponta para baixo, sobre a vítima | parada, a lâmina está deitada, acima da cabeça |
| preta e brilhante, com caveira | ferro velho com um fio claro; sem caveira nenhuma |

### Medidas
| Parte | Medida |
|---|---|
| **Cabo** | a haste torta da família até z 1795 (`../cajado.md`, 3.1), sem talhos; daí reto, Ø 38, até **z 2130**. Ponteira de madeira gasta, base em z 0 |
| **Pega** | Ø 37, z 1066 a 1246, em couro |
| **Manípulo 1** | toco torneado Ø 28 × 105, z **1010**, a sair para (-0,57; -0,82), para fora do corpo. Cabeça de Ø 34. Uma cunha no pé |
| **Manípulo 2** | igual, z **510** |
| **Encaixe** | espigão chato de 90 × 20 × 8 ao longo do cabo, z 2020 a 2110; argola de ferro de 34 de altura, Ø 50, em z 2070; cunha de 40; 6 voltas de corda por baixo |
| **Lâmina, costas (u, z)** | (0, 2094) (120, 2138) (260, 2184) (420, 2224) (580, 2249) (720, 2258) (820, 2254) (880, **2240**), no plano x = 0,82·u; y = -0,57·u |
| **Largura, para baixo das costas** | barba 95 na raiz, 84 em u 260, 62 em 580, 30 em 820, ponta de 6 |
| **Grossura** | chapa de 3; **nervo de 12 × 8 nas costas**, que lhe dá a sombra; fio picado, com três dentes rasos |

- **O fio é o lado de baixo**, o que olha para ele. A lâmina e o cabo estão no mesmo plano: com o cabo deitado, corta deitada.
- **O plano é o do báculo**, e é também o que a `scythe_spin` pede: 55° da frente, para a esquerda dele. No osso `RightHand`, a lâmina sai na direção (-0,97; -0,19; 0,17).
- As duas pegas são verdadeiras: a da mão direita à altura da anca e a outra um antebraço acima. Com a lâmina ao alto, a mão dele cai mesmo junto da primeira.
- **Sino:** o de sempre, em (0, -72, 1790), `sec_campainha_1`. ~2,6 kg.

### O que se vê
| Parte | A 64 px |
|---|---|
| Lâmina | risco de até 53 px (44 vista de frente), 3 a 4 de largo; quase o corpo inteiro dele |
| Fio claro | 1 px |
| Manípulos | dois dentes de 6 × 2 px no cabo |

### Alcance: 2,6 m não cabem no corpo
Medido no `animacao.md`: 1,59 m com lâmina a 90°, 1,93 a 115°. A 100° dá **~1,7 m** (calculado). Abrir mais o ângulo vira arma de guerra. Então: **o rasto da lâmina leva o golpe até
2,6 m**, desenhado pelo jogo, da ponta para fora, cinzento, em 216°. Se a leitura falhar, baixe-se a zona "da ponta" para 1,6 m em vez de esticar a lâmina.
Repete a cada 0,95 s; efeito a 0,45 s; ponto do efeito no meio da lâmina: (440, na mesma linha, 2190).

**Topo a 2258: passa o limite de 2150 do `kits.json`.** É a exceção desta arma. O raio também (900 contra 178). Ver riscos.

| Encontro | Folga pedida |
|---|---|
| Lâmina × capuz, parado e no `walk-loop` | 250 ou mais por cima |
| Lâmina × capuz e ombro, no `run-loop` (cajado cruzado à frente) | 40 |
| `ult_white_night`, cajado de través | a lâmina tem de ficar para a frente ou para cima, nunca para o rosto |
| Mão esquerda na haste (`pit` a z ~796, `ult_white_night` a z ~656) | 30 dos manípulos |
| Lâmina × chão na `death` | pode entrar até 5 |

| Nível | Lâmina | Cabo e argola | Luz |
|---|---|---|---|
| 1 de Couro | `ferro_velho` #6F6A64 com ferrugem, metal, rug. 0,62; fio #A8A29A, 0,34 | madeira #584A3C, 0,85; argola de bronze fosco; corda; couro na pega | nenhuma |
| 2 de Ferro | ferro martelado #4C5056, 0,48; fio #8A8E93 | rebites; um escorrido de cera na argola | nenhuma |
| 3 de Aço | aço #D0D6DD, 0,16, com um sulco de pena #3E4550 no meio | nervo de aço claro (com latão confundia-se com o 4 de longe); argola e sino de latão | nenhuma |
| 4 Gravado | aço escurecido #343942, 0,36, com trepadeira de ouro em 45% | nervo e argola de ouro | nenhuma |
| 5 Encantado | prata #DDE5EA, 0,20 | faixa de esmalte junto ao nervo, com runas | runas, 3,0 |
| 6 do Abismo | metal preto #1E1A24, 0,34, quina #7A6E8C, duas rachaduras | madeira preta; argola rachada | **violeta na escrita junto ao nervo**, 3,5; as rachaduras são pintadas, não acendem |

**Triângulos:** cheia 8 200 (cabo 2 900, manípulos 700, encaixe 900, lâmina 1 500, pega 500, sino 1 700). Leve **2 300** (700, 160, 260, 560, 140, 480).

---

## 2. Matraca
**Contorno: duas tábuas que se abrem em V, como a capa de um livro sem folhas.** Fechada, é uma tábua clara na mão; aberta, um V de 0,25 m de boca.

A da Dórdia é uma tábua só, com um batente **atado para não soar**. Esta é o contrário: só serve para soar.

| Parte | Medida |
|---|---|
| **Cabo** | Ø 37 na pega, z -80 a +80, couro; pomo de Ø 46 em baixo |
| **Tábua fixa** | **300 × 130 × 15**, z +95 a +395; cantos de cima boleados; dois nervos baixos por fora, como lombada de livro |
| **Tábua que bate** | igual, por trás da fixa (+y), com 2 de vão em descanso |
| **Dobradiça** | embaixo, em z +95: três elos de ferro e um pino Ø 9 × 138 |
| **Dentes** | cinco botões de madeira Ø 22 × 8 na face de dentro da tábua que bate, com cinco covas na outra: é madeira que bate em madeira |

- Total 475; ~0,9 kg. Vista a 52°: 8 × 11 px fechada, até 15 px de boca aberta.
- **As faces de dentro são sempre claras** (#B99A6C, polidas de bater), em todos os níveis menos no 5 e no 6. **Cada vez que abre, pisca um V claro; cada vez que fecha, apaga.** É isso que se lê.

### Osso e movimento
**`sec_matraca_1`**, filho de `mixamorig:RightHand`. Origem no pino da dobradiça, (0, +9, +95) na arma. Só roda em X. **0° = fechada (descanso); 58° = aberta; limite 62°.** Leva a tábua que
bate inteira, rígida. Animado quadro a quadro: mola não serve, porque o estalo tem segundo certo.
| Segundo (estalo a 0,35) | Ângulo | O corpo |
|---|---|---|
| 0,00–0,08 | 0° | a mão recua e sobe |
| 0,08–0,27 | 0 → **58°** | o braço avança; a tábua de trás fica para trás |
| 0,27–0,33 | 58 → 20° | o punho trava |
| **0,35** | **0°: o estalo** | braço parado à frente, à altura do peito |
| 0,38 / 0,43 | 9° / 0° | ressalto, só imagem |

- Repete a cada 0,60 s. **5º estalo:** abre a 62° mais devagar (estalo a 0,45 s) e ressalta duas vezes.
- **Alcance de 5 m:** não é da arma. O jogo desenha três arcos de som, cor de madeira clara, em 90°, e quem ouve encolhe.
- **Sem campainha:** na Semana Santa a matraca toma o lugar do sino, e aqui também. No `summon` dá **um estalo só, a 0,40 s**; no `order`, um a 0,35 s. Nas duas ações o osso precisa de chaves novas.

| Encontro | Folga |
|---|---|
| Tábua aberta × antebraço | 60 (a ponta dela fica 254 atrás e 254 acima da pega) |
| Matraca × capuz no golpe | 80 |
| Pena do tinteiro × tábua, braço baixo | 30 |

| Nível | Por fora | Dobradiça e pomo | Face de dentro |
|---|---|---|---|
| 1 de Couro | castanho cru #9A7A50, 0,80, uma racha cosida com corda | bronze fosco | clara |
| 2 de Ferro | madeira #40382F com cinta de ferro rebitada; cera pingada | ferro | clara |
| 3 de Aço | madeira #2A2624, 0,70, cantos de aço | latão | clara |
| 4 Gravado | capa de couro preto com trepadeira e quatro cantos de ouro | ouro | clara |
| 5 Encantado | madeira #2B3038, moldura de prata | prata | **esmalte com runas acesas: abre e a luz sai** |
| 6 do Abismo | osso negro #342E3B, rachado | metal preto | **violeta: abre como uma boca** |

**Triângulos:** cheia 4 200, leve **1 500** (cabo 300, tábuas 420 cada, dobradiça 160, dentes 200).

---

## 3. Raspadeira de copista
**É pequena e tem de continuar a sê-lo.** As verdadeiras tinham lâmina de 27 a 45. Aqui tem 150: **três vezes e meia o tamanho real**, e pára aí. O resto da leitura vem de outras cinco coisas:

| Recurso | Como | O que dá na tela |
|---|---|---|
| 1. Cabo comprido e **claro** | osso, 178 de comprido, contra a mão preta e o hábito carvão | 3 × 7 px claros |
| 2. Lâmina larga e **limpa** | a única coisa polida que ele tem no nível 1 | 3 × 6 px, com 1 px de brilho |
| 3. **Braço afastado do corpo** | parado, a mão a 0,45 m do eixo e a 0,35 m à frente, lâmina para a frente | nada claro à volta |
| 4. **O risco do golpe** | desenhado pelo jogo: branco frio, fino, 3 curtos e o 4º comprido, a **raspar para si**, nunca a furar | 20 a 40 px. É o que se vê em combate |
| 5. Faísca | um brilho de 2 quadros na lâmina no segundo do acerto | 4 px |

### Medidas (z 0 no meio da pega)
| Parte | Medida |
|---|---|
| **Cabo** | osso, z -92 a +86; Ø 37 na pega, 30 em baixo, com quatro facetas gastas do polegar |
| **Virola** | metal, 16 de alto, Ø 34 |
| **Lâmina** | z +98 a +248: **folha**, 150 de comprido, 56 no mais largo (a 60 da base), 5 nas costas |
| **Um lado só gasto** | do lado do polegar (+x) o contorno tem uma **cova de 8 de fundo e 80 de comprido**; do outro é direito |
| **Ponta** | redonda, raio de 9 |

**Não é punhal:** sem guarda, ponta redonda, cabo mais comprido que a lâmina, torta de um lado. Não é a faca da Marinha: aquela é um facão de 340 com cabo escuro. ~0,2 kg.
Marcas de tinta #1F1E24 na virola, só cor. Uma tira de linho de 20 dá duas voltas no fim do cabo.
**Campainha:** não cabe no osso de hoje, que fica 634 acima da pega. No `summon` ouve-se o toque e não se vê o sino. Decidir (seção 8).

| Nível | Lâmina | Cabo e virola |
|---|---|---|
| 1 de Couro | ferro limpo #A8A29A, metal, 0,34 | osso cru #B8A983; bronze fosco |
| 2 de Ferro | ferro #4C5056 com fio largo #8A8E93 | osso #CBBE9C com dois rebites; um pingo de cera |
| 3 de Aço | aço #D0D6DD, 0,16, fenda de pena | osso polido #E0D6BC; latão |
| 4 Gravado | aço escurecido, borda e trepadeira de ouro | osso limpo #DACDA8; ouro |
| 5 Encantado | prata; uma linha de runas acesas | osso prateado #C9D2D4; prata |
| 6 do Abismo | metal preto, **fio violeta aceso** (a lâmina é escura: lê-se pelo fio) | osso negro #342E3B |

**Triângulos:** cheia 2 600, leve **900** (cabo 340, virola 100, lâmina 380, tira 80).

---

## 4. Mão esquerda
**Nada fica na mão.** Os três pendem do **mesmo sítio: a anca esquerda, atrás do livro.** Do lado da mão, ao alcance dela, fora do caminho dela.

**Por que não na mão:** no `harvest`, no `breath`, no `ult_tenebrae` e no `cast` a palma está aberta e é dela que sai o efeito; e parada, ela conta o terço, que é como o conhecemos.
**Por que não no antebraço:** está dentro da manga larga: não se via, e no `snuff` e no `shroud` a manga varre.
**Por que não ao peito:** é lugar do encaixe `peito`.

### Como se prende (igual nos três)
- **Uma argola em D** igual às do cinto, em **+125°** (0° = frente), fundo em z 0,912. O livro ocupa de +60° a +100°; o painel das costas começa a +146°. Meia largura do objeto: até 60.
- Duas laçadas de couro Ø 5 e 40 de comprido, a passar **por baixo** da Bacia.
- **Peso: `prender_ponto`,** os pesos de **um ponto só da saia** (+125°, z 0,80; na prática `sec_barra_TE` e `sec_barra_E`). É o que o livro já faz a 70%. **Não precisa de osso novo**, balança com o pano e não o fura. A
  argola fica em `Hips`; as laçadas passam de um para o outro.
- **12 de folga da saia**, com os 14 pregados; centro a (0,24; 0,17; 0,73) m.

| Gesto | Onde vai a mão esquerda (x, y, z) | O objeto |
|---|---|---|
| `cast` | paira sobre a runa do livro | atrás do livro, 40 livres |
| `summon` | à frente, palma para baixo | longe |
| `burst` | (0,45; -0,19; 1,34) | longe |
| `breath` | (0,20; -0,77; 1,20) | longe |
| `shroud` | fecha a manga no rosto | longe |
| `harvest` | (0,33; -0,79; 1,03) | longe |
| `snuff` | (0,59; -0,28; 1,20) | não se usa: é do Tenebrário, que é de duas mãos |
| `ult_tenebrae` | (0,55; -0,19; 1,66) | longe; à vista, na saia |
| **`dash`** | (0,43; 0,01; 0,95), manga para trás | **o mais justo:** ~300 da mão; a manga larga tem de passar a 40 |
| `death` | cai de bruços sobre o ombro esquerdo | o objeto fica atrás e em cima; pode entrar 10 no chão |

**Limite honesto:** de frente o corpo tapa-os quase todos. De costas e de lado leem-se. Os que têm luz deitam-na na saia e no chão, e isso vê-se de todos os lados: é o jogo que a põe.

### 4.1 Rolo dos mortos
Os mosteiros mandavam de casa em casa um rolo de pergaminho com o nome dos seus mortos, para que rezassem por eles. Este não chegou a sair: não sobrou mensageiro (novo).
- **Rolo** a prumo, Ø **84** × 270 de pergaminho, com dois botões de madeira Ø 50 × 30: 330 ao todo, z 0,875 a 0,545. Atado ao meio com cordão.
- **Uma ponta solta** de 84 × 110, colada ao rolo, com linhas escritas que não se leem.
- **Duas linhas acesas em volta do rolo**, de 9 de altura, a 80 e a 190 do alto. **São as duas cargas:** o jogo apaga uma de cada vez. Verde-água porque há nome escrito.
- 5 × 12 px claros sobre o carvão: o que melhor se lê dos três. Cheia 1 900, leve **620**.

### 4.2 Candeia de finados
Luz fria dentro de chifre. **Lá dentro não há vela nem chama:** há uma folha dobrada do livro, com nomes, e é ela que alumia (novo).
- **Caixa** de 104 × 104 × 130, quatro colunas de 12, telhado de quatro águas com 50, argola em cima: 190 ao todo, z 0,87 a 0,68.
- **Quatro vidros de chifre** de 74 × 104, abaulados 5, opacos: a luz é pintada neles, mais forte em baixo, com o contorno da folha dobrada a escuro. #3DFFC4, emissão **1,6**; veio de chifre #2C6B5C.
- **Nenhum amarelo, nenhuma forma de gota, nenhum tremor de fogo.** Respira: ±15% em 5 s.
- 6 × 12 px. Os 6 m do efeito são um círculo fraco no chão, do jogo. Cheia 2 400, leve **780**.

### 4.3 Relicário
- **Tubo de cristal** a prumo, Ø 44 × 86, entre duas tampas torneadas Ø 60 × 28, com quatro hastes finas de Ø 6: 150 ao todo, z 0,87 a 0,72. Remate de cruz não: um botão.
- Dentro, **uma falange** de osso claro de 52, deitada em linho. Osso limpo.
- **Apagado quase sempre.** Quando dispara, o osso acende por 1,2 s, até 4,0, e a luz sai pelo tubo: 4 × 8 px, visíveis só aí. Cristal opaco com reflexo pintado: sem transparência.
- Cheia 1 800, leve **560**.

| Nível | Botões, armação, tampas | O resto |
|---|---|---|
| 1 de Couro | castanho cru e bronze fosco | pergaminho #C2AE84; chifre turvo; cordão de corda |
| 2 de Ferro | ferro rebitado | cera pingada no fecho |
| 3 de Aço | aço com fio de latão | pergaminho #D8CDAE; fita preta |
| 4 Gravado | aço escurecido com trepadeira de ouro | janela de quatro lobos no telhado ou na tampa |
| 5 Encantado | prata e esmalte | runas em volta |
| 6 do Abismo | metal preto, rachado de violeta | **a luz de dentro continua verde-água**: é dos mortos, não da armadura |

---

## 5. Linha Da Cova
**"Quem cava sozinho amarra-se bem."** O que ele vestia para arrastar os mortos até a cova: couro cru, corda e lama. A Do Ossário defende, a Do Claustro cumpre a regra; esta **trabalha**.

### Como se distingue a 52°
| | Do Ossário | Do Claustro | **Da Cova** |
|---|---|---|---|
| Desenho visto de cima | losango: dois ombros em degrau | anéis, um dentro do outro | **um X ocre no cinza, e duas faixas a descer** |
| Cor no nível 1 | castanho escuro e osso | branco e preto | **ocre #B58E5E e corda clara, com lama escura na borda** |
| Ombros | altos, até 75 | nenhum | **baixos: 12 à direita, 22 à esquerda, desiguais** |
| Mãos | cano no antebraço | manga branca | **mãos e punhos grossos, de corda** |
| Em baixo | asas na cintura | barra branca no chão | **duas línguas de couro com joelho** |

**Valores** (luminância linear): couro cru 0,30; corda clara 0,38; mozeta 0,17; hábito 0,04; lama 0,05. O ocre fica entre o branco do Claustro (0,56) e o castanho do Ossário (0,10): três
famílias, três valores. Quem não distingue cor lê o desenho: losango, anéis, X.

### 5.1 Carapuço (`cabeca`)
Dois panos de couro cru por cima do capuz, cosidos ao meio.
- **Casca** do alto do capuz, 6 por fora, 4 de espessura, com os limites da Coifa: até z 1,675 dos lados e 1,640 na nuca, onde o capuz é 100% `Head`.
- **Uma costura só, da testa à nuca,** em corda Ø 10 deitada, ponto largo. **Beira enrolada de 24**, escura de lama. A Coifa tem três costuras finas e é branca.
- **Nuca:** a corda sai em duas pontas de 50 coladas. **Boca:** um pano de saco escuro #4A3D30, dentro do capuz, 14 ou mais abaixo dos olhos.
- 13 × 11 px ocre com anel escuro. Cheia 3 000, leve **1 150**. Osso `Head`.

### 5.2 Arreio de cova (`peito`)
O arreio de carregar os mortos até a cova. **É a peça que faz a linha.**
- **Duas tiras de couro cru de 58 × 6**, pelo caminho das correias de hoje, cruzadas **à frente e atrás**, com beira de lama de 8. Fivela de 50 × 36 em cada ponta da frente.
- **Argola Ø 64** onde se cruzam à frente, z 1,325. Atrás, sobre o lugar da vértebra-mestra, um **nó de corda** de 90 × 70 × 18: era ali que se prendia a corda de arrasto.
- **Ombro direito: um coxim** de couro de 130 × 150 × 12, gasto da vara. **Ombro esquerdo: uma meada** de cinco cordas Ø 20 lado a lado, |x| de 165 a 265, da frente (z 1,28) às costas (z 1,28). Nada passa de 22.
- **Coluna:** as 14 vértebras e o sacro ficam, em osso cru com terra nas cavidades; sem trilho. São as costas dele.
- Pesos: tiras, meada e coxim com os da mozeta, sem `Arm`; argola `Spine2`; nó com os de um ponto só. Os ossos `sec_ombro_*` ficam sem uso.
- X de 3 px de grossura e ~28 de largura. Cheia 11 800 (coluna 3 600, tiras 2 400, meada 2 600, coxim 900, fivelas e argola 1 300, nó 1 000). Leve **3 900** (1 450; 800; 800; 250; 300; 300).

### 5.3 Luvas de corda (`bracos`)
- **Punho e antebraço:** 8 voltas de corda Ø 14, de 22 a 134 acima do punho, irregulares; 13 de altura. Nas duas bocas, couro virado.
- **Direita:** as voltas abrem na **janela de 24 × 84** do dorso, atravessada só por dois cordões: a veia acesa continua à vista.
- **Mão:** meia-luva de couro cru no dorso, dos nós dos dedos ao punho, 6 de grossura. **Na palma, 1,5 no máximo**, senão a mão deixa de fechar no Ø 37. Dedos nus: a direita mostra as pontas pretas, a esquerda as manchas de tinta.
- **Esquerda:** a luva pára **12 antes das voltas do terço** e nada toca o fio.
- Ossos: `ForeArm` e, novidade neste encaixe, **`Hand`**. Nenhum dedo.
- 8 × 6 px, a mão quase o dobro. Cheia 3 300, leve **1 100**.

### 5.4 Joelheiras (`pernas`)
O joelho está debaixo da saia. Então elas **vestem-se por fora**, como safões curtos: duas línguas de couro que pendem do cinto por corda e engrossam no joelho.
- **Cada língua:** centro a **±46°**, de z **0,780** a **z 0,400**; 100 de largo em cima, 150 do joelho para baixo; 5 de espessura.
- **Entre elas cai o escapulário**, que ali tem 245: a beira de dentro passa até 30 por baixo dele, com 3 de espessura. O livro (de +60° em diante) e o tinteiro (-64°) roçam a beira de fora: 3 também.
- **Joelho:** almofada de 150 × 170, z 0,43 a 0,60, até **22** para fora, com três costuras de corda e o couro gasto mais claro no meio. Lama daí para baixo.
- **Presas** ao cinto por duas cordas Ø 8 cada, de z 0,95 a 0,78, deitadas na saia; em baixo, por uma corda que some atrás da língua. Não dão a volta à saia.
- **Abre a mesma exceção da Barra pesada:** é couro mole que **copia os pesos do ponto da saia por baixo**, assente na crista das pregas e não no fundo. Na leve nasce do `corpo.glb` leve.
- 9 × 14 px cada, de frente. **De costas não se veem.** Cheia 2 600, leve **900**.

### 5.5 Tamancos (`pes`)
- Sola de pau de **34 de altura à vista**, por fora da bota: a parede sobe do chão, o pé **não sobe**. 12 por fora; bico que levanta 20. Peito do pé em couro cru, com pregos.
- `Foot` e `ToeBase`, divididos na dobra. Lama até meia sola.
- 5 × 4 px, ao andar. Fraco, como todos os pés: o que os dá é o **som** de madeira. Cheia 1 600, leve **620**.

### Os seis níveis: só duas imagens
Mesma malha, UV e relevo; trocam a imagem de cor e a de rugosidade e metal, como na Do Claustro (`design-familia-2.md`, 7). Rebite, debrum, racha e costura nova são **pintados**; o relevo é o do nível 1.
**A ideia: quem carrega é a corda.** Na Do Claustro muda o pano; aqui o couro escurece logo no 2 e **é a corda que sobe de nível**.

| Nível | Couro | Beira, 10 (a de lama do 1) | Corda | Metal (argola, fivelas, pregos) | Sujidade |
|---|---|---|---|---|---|
| 1 de Couro | cru #B58E5E, 0,82 | lama #3A2F25, 0,55 | #B7A57C, 0,92 | bronze #7D6238, metal 1, 0,60 | lama |
| 2 de Ferro | marrom **#5A3B27**, 0,60; crista #7E5638 | costura clara #B7A57C, ponto de 14 × 4 | #B7A57C, 0,92; pontas alcatroadas #40382F | ferro #4C5056, metal 1, 0,48; quina #8A8E93 | **escorridos de ferrugem** #6B4630 por baixo do metal, 8 × 30 |
| 3 de Aço | #3A281D, **encerado**, 0,42 | **aço #D0D6DD, metal 1, 0,20** | branca #DCD3BE, 0,85, com um fio de latão #C8A050 em cada três | aço; argola de latão | nenhuma; riscos claros de uso |
| 4 Gravado | #17181C, 0,50, com trepadeira de ouro de 8 em um terço | ouro #D2A24C, metal 1, 0,28 | **cordão de ouro** #D2A24C, metal 0,8, 0,42; vale #6B4A1E | ouro | nenhuma |
| 5 Encantado | ardósia #2B3038, 0,50 | prata #DDE5EA, metal 1, 0,22 | prata #C9D2D4, 0,50; **vale entre os fios #3DFFC4** | prata | nenhuma |
| 6 do Abismo | metal preto #1E1A24, metal 1, 0,38, com rachas #9A4DFF de 4 | quina #7A6E8C, metal 1, 0,30 | raiz #342E3B, 0,60; crista #7A6E8C; **vale #9A4DFF** | metal preto | nenhuma |

| Nível | De cima | Do Claustro, mesmo nível | Do Ossário, mesmo nível |
|---|---|---|---|
| 2 | X marrom de contorno claro, corda clara | cinza com listras | placas de ferro |
| 3 | **X preto com dois fios de aço**, corda branca | branco com anel preto | aço claro nos ombros |
| 4 | **corda de ouro**, X preto | pano de ouro | chapa escura com fio de ouro |
| 5 | X ardósia de contorno de prata, corda acesa por dentro | verde-negro com uma linha | prata com cristais |
| 6 | X preto de contorno lilás, corda com veias violeta | cinza pálida com anel preto | preto com garras |

| Peça | O que muda além das cores |
|---|---|
| **Carapuço** | beira enrolada de 24: no 3 a 5 leva a cor da **beira**; no 2 fica #40382F e no 6, #7A6E8C só na quina. A corda da testa à nuca é a do nível. Trepadeira no 4 e três rachas no 6, a sair da corda. Boca: a cor do couro a 60% |
| **Arreio** | as duas bordas das tiras em 10; rebites pintados Ø 12 a cada 60, no eixo, nos níveis 2 e 3; trepadeira só nas tiras; **meada e nó** são a mancha do nível. Coxim: gasto claro no meio até o 3. Coluna: osso do nível (#CBBE9C, #E0D6BC, #DACDA8, #C9D2D4, #342E3B com quina #7A6E8C) |
| **Luvas** | as oito voltas são a peça: corda do nível. Dorso em couro com beira. **Palma sempre fosca**, 0,80 ou mais |
| **Joelheiras** | beira de 10 em volta da língua; as três costuras do joelho na corda do nível; o meio gasto, #7E5638 no 2 e #5A4030 no 3; trepadeira no joelho no 4; uma racha de 6, da almofada à ponta, no 6 |
| **Tamancos** | sola #40382F, #2A2624, #2E211C, #2B3038, #342E3B; **filete de 8 no alto da sola** na cor da beira; pregos do metal; lama só no 1, terra seca #6A5844 no 2 |

- **O X não pode sumir na mozeta:** do 2 ao 6 o couro é escuro e a beira clara faz o contorno. Medir em cinza a 64 px. A beira de 10 dá só 0,6 px: se falhar, alargar a 14 antes de clarear o couro.
- **Luz:** sem emissão, o vale entre os fios é só cor. **Uma terceira imagem, só no Arreio:** o vale da meada e do nó, em cinza, 512 na cheia e 256 na leve, comum ao 5 (#3DFFC4, 2,0) e ao 6 (#9A4DFF, 2,5). Opcional.

---

## 6. Misturar sem furar
| Encontro | Regra |
|---|---|
| Carapuço × Ombreiras e Cilício | nada abaixo de z 1,640; o mesmo da Coifa |
| Máscara (garras do nível 6) × meada | a garra acaba a \|x\| 0,20 e z 1,63 ou mais; a meada está em z ~1,42 |
| Coifa × Arreio | sem contato |
| Arreio × nuca | nó e tiras a 5 ou menos com \|x\| até 100 e z de 1,39 a 1,50; o nó fica abaixo |
| Luvas × terço, pena | 12 e 30 |
| Joelheiras × escapulário, livro, tinteiro | os dois últimos já andam a 5 a 17 da saia: **beiras afinadas a 3** |
| Joelheiras × Botas, Sandálias | acabam em z 0,40: longe |
| Tamancos × Barra pesada | bico a 20; conferir no `run-loop` |
| Objeto da esquerda × Bacia (garras do 6 saem 40) | o objeto começa em z 0,875; a Bacia acaba em 0,945 |
| Objeto da esquerda × Barra pesada | acaba em z 0,545; a Barra em 0,195 |

**Quanto parece misturado de propósito:** cada peça da Da Cova traz corda, e a corda já existe no hábito. É ela que liga as três linhas.

## 7. Orçamento
| Encaixe | Peça | Cheia | Teto | Leve | Teto | Textura leve |
|---|---|---|---|---|---|---|
| arma | Gadanha | 8 200 | 14 000 | 2 300 | 3 950 | 512 |
| arma | Matraca | 4 200 | | 1 500 | | 512 |
| arma | Raspadeira | 2 600 | | 900 | | 256 |
| esquerda | Rolo / Candeia / Relicário | 1 900 / 2 400 / 1 800 | dentro da arma | 620 / 780 / 560 | dentro da arma | 256 |
| cabeca | Carapuço | 3 000 | 4 500 | 1 150 | 1 850 | 512 |
| peito | Arreio de cova | 11 800 | 14 000 | 3 900 | 4 950 | 512 |
| bracos | Luvas de corda | 3 300 | 3 500 | 1 100 | 1 150 | 512 |
| pernas | Joelheiras | 2 600 | 3 500 | 900 | 1 050 | 512 |
| pes | Tamancos | 1 600 | 4 500, com a bota | 620 | 850 | 256 |

- **Curta mais objeto, pior caso:** 1 500 + 780 = 2 280 de 3 950 na leve; 6 600 de 14 000 na cheia.
- **Da Cova inteira com Gadanha, leve:** 16 210 + 7 670 + 2 300 = **26 180**, em 7 desenhos. Com curta e objeto, 26 160, em **8**.
- **As luvas são a peça mais apertada** (50 de sobra). Se passar, cinco voltas de corda em vez de oito.

### Superfícies do nível 1
| Superfície | Cor | Rugosidade | Relevo e desgaste | De onde |
|---|---|---|---|---|
| `couro_cru` | #B58E5E, crista #CDA878, vale #6B4E30 | 0,82 | pele grossa, dobra dura, pelo raspado em manchas; claro onde roça | pintor `couro`, mais claro e seco |
| `lama` | #3A2F25, seca #6A5844 | 0,55 úmida, 0,92 seca | crosta de 1, com borda rachada; só nas beiras | pintura |
| `corda_clara` | #B7A57C | 0,92 | três fios, pelo solto, encardida nas pontas | pintor `corda` |
| `ferro_velho` | #6F6A64, ferrugem #6B4630 | 0,62, metal 1 | picado, martelado na beira do fio | pintor `ferro_batido` |
| `ferro_limpo` | #A8A29A | 0,34, metal 1 | riscos finos num sentido só | `metal_nobre` |
| `castanho_cru` | #9A7A50, dentro #B99A6C | 0,80; dentro 0,45 | veio reto, covas de bater | pintor `madeira` |
| `pergaminho` | #C2AE84 | 0,82 | o do Cilício | já existe |
| `chifre_aceso` | #3DFFC4 sobre #2C6B5C | 0,35, emissão 1,6 | veio ondulado; folha a escuro | novo, a partir de `luz_limpa` |

## 8. Riscos e o que decidir
**Arriscado de modelar, do pior para o menor**
1. **Gadanha nas ações que não são dela.** Tem 0,9 m para um lado. `run-loop`, `dash`, `attack_1` a `attack_3`, `ult_white_night` e a `death` foram medidas com cabeças de raio 178. Correr `medir-kits` com uma lâmina de caixa **antes** de modelar.
2. **Joelheiras** sobre 14 pregas, ao correr: 5 de couro entre a saia e o livro.
3. **Luvas:** corda e couro a dobrar no punho com até 72° de torção no `attack_2`. Deixar 25 livres na dobra.
4. **Meada** no ombro esquerdo quando o braço sobe no `ult_tenebrae`.
5. **Matraca:** depende do osso novo no `corpo.glb`, cheio e leve, e da pega curta, que ainda não existe.

**Ações que contam com um cajado até o chão** e ficam estranhas com arma curta: `cast` (a ponteira bate), `pit` (crava), `shroud`, `ult_white_night` (deita-o de través), `summon`, `order` e o `idle-loop`. As curtas precisam de parado e de
variante para estas, ou o jogo troca para o báculo durante o gesto.

**Decidir**
1. Campainha com a Raspadeira: ouve-se e não se vê (proposta), ou uma pequena pendurada no cinto.
2. Alcance da Gadanha: rasto até 2,6 m (proposta) ou número menor no livro.
3. O nome da família "Relicário de prata": só é de prata no nível 5. Proposta: **Relicário**.
4. Histórias marcadas (novo): erva sobre as covas, rolo que não saiu, folha dentro da candeia.
5. A `scythe_spin` aponta para `arma_t3`; passa a usar `arma_gadanha`.

**Decidido pelo Diretor (2026-12-24):**
- **Gadanha:** o rasto leva o golpe até 2,6 m. Topo e raio acima do limite são exceção desta arma, se a prova com a lâmina de caixa passar em todas as ações.
- **`sec_matraca_1`:** entra no corpo cheio e no leve quando a Matraca for modelada.
- **Campainha com a Raspadeira:** ouve-se e não se vê.
- **Armas curtas:** têm parado, andar e correr próprios. Nos gestos que pedem o cajado no chão, o báculo aparece na mão em luz fria (0 a 0,10 s) e some no fim (últimos 0,15 s ou saída). Combinado com o jogo, que usa a malha de `glb_leve/arma_t0.glb`.
- **Joelheiras** por fora da saia. O nome é **Relicário**. As histórias marcadas (novo) estão aprovadas.

## 9. Fontes
Só li resumos de busca (24/12/2026). Não abri páginas nem vi imagens.
| O quê | Fonte | O que ficou no desenho |
|---|---|---|
| Partes da gadanha: ponta, costas, barba, espigão, argola, cabo, pegas; cabo de ~170 cm | [Wikipedia, Scythe](https://www.wikipedia.org/wiki/Scythe) | argola, cunha, barba, duas pegas |
| Pega da mão direita à altura da anca; a outra um antebraço mais 5 cm acima | [Scythe Cymru](https://www.scythecymru.co.uk/scythe-quick-set-up-guide), [sensenwerk](https://sensenwerk.de/en/scythe-knowledge/adjusting-the-scythe-correctly/) | 500 entre manípulos |
| Gadanha e cabo em catálogo de alfaias portuguesas | [Etnográfica Press](https://books.openedition.org/etnograficapress/1040?dir=prev) | só que existem; sem medidas |
| Matraca no lugar dos sinos no fim da Quaresma | [Wikipedia, Crotalus](https://www.wikipedia.org/wiki/Crotalus_(liturgy)), [Museu de Angra](https://museu-angra.cultura.azores.gov.pt/en/?p=19842) | sem campainha |
| Faca de raspar achada em Pasym, Polônia: duas lâminas, 42 e 27 mm, menos de 10 cm ao todo | [Ancient Pages](https://www.ancientpages.com/?p=21426), [Atlas Obscura](https://atlasobscura.com/articles/found-medieval-knife-used-like-eraser-scribe-manuscripts-parchment) | tamanho real, e quanto exagerei |
| Lâmina de raspar em folha; um lado curvo, outro direito | [Museu MOT](https://mot.be/resource/Tool/penknife?lang=en) e a mesma busca | contorno |
| Rolo dos mortos levado de casa em casa; ~20 a 25 cm de largo | [Enciclopédia Católica](https://www.newadvent.org/cathen/13208a.htm), [Wikipedia](https://en.wikipedia.org/wiki/Mortuary_roll) | 270 de altura |
| Lanternas com vidros de chifre | [blog sobre manuscritos](https://willscommonplacebook.blogspot.com/2010/03/medieval-lanterns-with-horn-panes.html?m=0) | quatro vidros |
| Relicário com cristal e portinhola; relicário pendente c. 1350 | [Walters](https://art.thewalters.org/detail/25190/), [V&A](https://collections.vam.ac.uk/item/O18991/pendant-cross-unknown/) | tubo com osso |
| Socos com sola de pau | [Wikipedia, Patten](https://www.wikipedia.com/wiki/Pattens) | sola alta |

**Sem fonte:** medidas de lâmina de gadanha do século XIV, matraca de duas tábuas, botões de madeira no rolo, candeia de folha, arreio de carregar mortos, luva de corda, safões curtos. São invenção plausível.

**Decidido pelo Diretor (2026-12-24), níveis:** a imagem de luz do Arreio de cova entra (uma, em cinza, a mesma no 5 e no 6). Nas armas novas e na mão esquerda, rebites e cera do nível 2 são só pintados: a forma não muda de nível para nível.
