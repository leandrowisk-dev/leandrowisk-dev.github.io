# Venâncio Cardo: kits de armadura e arma

São 6 conjuntos de 6 peças (36 no total), para equipar e trocar no dungeon roguelike. O jogador
mistura níveis à vontade. O contrato para máquina é o `kits.json`; este arquivo explica as
decisões. **O nível 3 é o visual base do personagem.** Mudou em 22/12: capuz sem cauda, sem almas
flutuando, capa dos ombros mais curta e cajado novo (`cajado.md`).

Convenções: frente = -Y, esquerda dele = +X, medidas em mm, alturas (z) em m na T-pose. Na saia,
0° = frente, + = esquerda dele, 180° = costas.

## 1. A escada em uma olhada
A história da escada é a dele: o homem que cavou as covas vira o escrivão, veste o tesouro do
abade, acende a lanterna e acaba no silêncio que mais teme.

| Nível | Conjunto | De onde vem no roteiro | Família de material | O que muda na silhueta |
|---|---|---|---|---|
| t1 | **Coveiro da Peste** | inverno de 1348, 41 covas cavadas com o que tinha à mão | estopa, burel, corda, osso com terra | capuz de saco fofo com remendo, ombro caído, braços finos sem cortina, saia curta com os pés à mostra, pá no lugar do cajado |
| t2 | **Copista do Ermo** | o monge limpo e exato do scriptorium | lã crua clara, lã preta, couro de encadernação | ombros de couro com nervos de lombada, castiçal em triângulo no lugar do crânio |
| t3 | **Escrivão dos Mortos** | o apelido que a aldeia lhe deu | lã, osso, ferro negro, couro | omoplatas, coluna inteira, báculo de vértebras com o crânio do abade dentro da curva |
| t4 | **Relicário do Abade** | os paramentos e o tesouro com que Dom Ourique devia ter sido enterrado | lã vinho, ouro velho, cristal, osso limpo | cúpulas de ouro nos ombros, báculo em T de ouro com o crânio no alto |
| t5 | **Vigília das Almas** | os irmãos voltam às vésperas e cantam com ele | mortalha azul-cinza, prata rendada, chama azul | uma lanterna acesa em cada ombro, chamas na barra, torre acesa no cajado |
| t6 | **Silêncio do Abismo** | o medo dele: o silêncio absoluto | lã negra, osso enegrecido, luz violeta | arco atrás da cabeça, costelas abertas atrás dos ombros, saia larga fendida, garra de costelas no cajado |

**A coluna conta a escada:** 5 vértebras amarradas (t1), 9 em ordem (t2), as 14 com o sacro (t3),
as 14 engastadas em ouro (t4), a medula acesa (t5) e a coluna que abriu as costelas (t6).
O rodapé com 41 marcas, uma por irmão, continua em todo escapulário: risco de carvão, ponto de
linho, bordado, ouro, azul e, no t6, marcas apagadas.

**Vizinhos não se repetem.** t1 é claro em cima e pardo; t2 inverte os valores do t3 (saia clara e
capuz preto, contra saia escura e capuz claro); t4 troca a cor do pano para vinho; t5 vai para o
azul médio; t6 volta ao escuro, mas com outra forma. Nenhum par vizinho divide a mesma ombreira
nem a mesma cabeça de arma.

### Nomes no jogo
O encaixe tem um nome fixo na classe, como o Mago tem Chapéu e Manto.

| Encaixe | Nome na classe | t1 | t2 | t3 | t4 | t5 | t6 |
|---|---|---|---|---|---|---|---|
| `cabeca` | Capuz | Capuz de Coveiro | Capuz de Copista | Capuz do Escrivão | Capuz do Abade | Capuz da Vigília | Capuz do Silêncio |
| `peito` | Escapulário | Avental de Coveiro | Escapulário de Copista | Escapulário do Escrivão | Escapulário do Abade | Escapulário da Vigília | Costelas do Silêncio |
| `bracos` | Mangas | Tiras de Coveiro | Mangas de Copista | Mangas do Escrivão | Mangas do Abade | Mangas da Vigília | Mangas do Silêncio |
| `pernas` | Hábito | Hábito de Coveiro | Hábito de Copista | Hábito do Escrivão | Hábito do Abade | Hábito da Vigília | Hábito do Silêncio |
| `pes` | Panos dos pés | Trapos de Coveiro | Alparcas de Copista | Panos do Escrivão | Sapatos do Abade | Passos da Vigília | Passos do Silêncio |
| `arma` | Cajado | Pá de Coveiro | Tenebrário de Finados | Cajado do Escrivão | Báculo do Abade | Lanterna dos Mortos | Voz do Abismo |

### Tipo de malha
(a) mesma malha, outra pintura. (b) mesma malha com peças rígidas a mais ou a menos. (c) pano novo.

| | t1 | t2 | t3 | t4 | t5 | t6 |
|---|---|---|---|---|---|---|
| Capuz | **c** | a | a | b | b | b |
| Escapulário | **c** | b | a | b | b | b |
| Mangas | b | b | a | b | b | b |
| Hábito | **c** | a | a | b | b | **c** |
| Pés | b | b | a | b | b | b |
| Arma | b | b | base nova | b | b | b |

Pano novo só em 4 das 36 peças, e todo ele sai dos geradores que já existem no
`simular_pano.py`, com outros parâmetros (estão no `kits.json`, campo `gerador`).

## 2. Onde cai cada malha de hoje

| Vai para | Malhas |
|---|---|
| **Corpo base** (não troca) | `corpo`, `olhos`, `barba`, veias, `meias`, `cinto_couro`, `cinto_argolas`, livro, corrente, tinteiro com pena, `cranio_cinto`, `rosario` |
| `cabeca` | `capuz`, `capuz_forro` |
| `peito` | `mozeta`, `habito_tronco` (só o tronco), `escapulario_frente`, `escapulario_costas`, `escapulario_coluna`, `escapulario_franja`, `ombreira_esquerda`, `ombreira_direita`, `ombreira_correias` e a faixa franzida da saia acima da corda |
| `bracos` | a manga justa esquerda do `habito_tronco`, `manga_esquerda`, `manga_direita`, `faixa_braco`, `bracadeira` |
| `pernas` | `habito_saia` (abaixo da corda), `cinto_corda` |
| `pes` | `pes_panos` |
| `arma` | `cajado_haste` (haste, ponteira, virola, curva de vértebras e crânio do abade) e `campainha` |

Quatro decisões precisam de motivo:
- **O escapulário inteiro é do `peito`** (seção 3).
- **Capuz e mozeta se separam**, embora sejam um pano só. A ombreira assenta na mozeta e usa os
  pesos dela, então as duas têm de andar no mesmo encaixe. A costura já existe no modelo e vira a
  divisa.
- **O cinto de couro é do corpo base**, porque livro, tinteiro e crânio pendem das argolas dele. A
  forma nunca muda, mas a **cor do couro e da ferragem segue o hábito equipado**, para um cinto
  castanho não sobrar no meio de um conjunto preto.
- **A campainha existe nas 6 armas**, no mesmo ponto. É a assinatura sonora dele, e assim um só
  osso (`sec_campainha_1`) serve a todas.

## 3. O escapulário, que atravessa peito e pernas
**Decisão: frente, costas, coluna e franja são uma peça só, do `peito`, e pendem livres sobre a
saia.** É como a roupa funciona de verdade: o escapulário entra pela cabeça e cai por cima do
hábito. Partir o painel na cintura cortaria a coluna em duas metades de níveis diferentes, e a
coluna é a marca dele.

| O jogador troca | O que acontece | Por que não sobra buraco nem pedaço solto |
|---|---|---|
| só o `peito` | o painel inteiro troca | a saia é um tubo fechado e pintado nos 360°, inclusive atrás do painel. Se o painel novo for mais curto (t1), aparece saia pronta |
| só as `pernas` | a saia troca por baixo do painel | toda saia tem a mesma superfície na faixa onde o painel encosta (regra J6), e o painel usa sempre os pesos da saia t3 |
| `peito` t5 com `pernas` t1 | o painel comprido passa por cima da saia curta | a barra do painel da frente fica em z 0,44 e a de trás em z 0,23; a saia curta termina em z 0,17 |

O preço: o desenho mais forte da saia fica dos lados, porque a frente e as costas já têm dono. Por
isso as fendas do t6 e as chamas mais altas do t5 ficam fora do setor do painel.

## 4. Regras de junção (valem para os 36)
Cada peça é conferida **contra este gabarito, e não contra as outras 35**. São 36 conferências, em
vez de 7 776 combinações de roupa.

| # | Junção | Regra |
|---|---|---|
| J1 | capuz × mozeta | Todos terminam no mesmo **anel da gola** (a costura atual, z ~1,42), com os mesmos vértices e pesos. Com níveis diferentes, o jogo liga a `capuz_vira`: tira de 22 × 3 mm, do pano do capuz, 4 mm por fora da mozeta. Com níveis iguais ela fica desligada |
| J2 | nuca × costas | O pano da nuca assenta nos ombros: até 100 mm do eixo, z 1,39 a 1,50, nada do peito passa de 5 mm de altura. A correia das costas (z ~1,36) cruza logo abaixo |
| J3 | cabeça × ombros | Esfera da cabeça: raio de 270 mm com centro em (0; 0; 1,66). Rígida do capuz fica dentro. Rígida do peito acima de z 1,45 fica fora, com 15 mm de folga. A cabeça gira ±30° sem bater |
| J4 | peito × saia | Corte em **z 1,000**. A faixa franzida acima dele passa para o peito. A corda (z 0,987 a 1,013) existe em todo nível e cobre a linha |
| J5 | escapulário × cinto | De z 0,915 a 1,020 todo painel tem a forma do t3: na frente 245 mm e por baixo de corda e cinto; atrás 225 mm e por cima dos dois. Nada rígido na frente |
| J6 | painel × saia | De -35° a +35° (z 0,915 a 0,42) e de 150° a 210° (z 0,915 a 0,21), nenhuma saia passa da superfície da t3. Pode ficar até 20 mm para dentro. Sem fenda e sem rígida |
| J7 | props × saia | De +50° a +110° e de -50° a -125°, z 0,56 a 0,925, a saia segue a t3 com 5 mm de tolerância: ali encostam livro, tinteiro e crânio. **Forma livre só abaixo de z 0,56** |
| J8 | mozeta × mangas | Mozeta mínima: chega a 250 mm do eixo e desce até z 1,28 na frente, 1,29 dos lados e 1,26 atrás, na pose de costura (a do t3 ficou curta: 1,27 / 1,27 / 1,25). A manga pendente nasce a 100 mm da junta do ombro, já no modelo base, com a raiz debruada; a mozeta cobre essa raiz por 40 a 50 mm em cima do braço e 10 mm dos lados |
| J9 | mangas × mãos | Rosário e punho esquerdo sempre à vista. À direita, a braçadeira vai de 22 a 150 mm do punho, tem até 14 mm de altura e janela de 24 × 84 sobre a veia. A faixa de linho existe em todo nível |
| J10 | saia × pés | O calçado cobre até z 0,16, passa no máximo 14 mm da bota atual e nunca desce do chão. A meia é do corpo base, então a saia curta não mostra pele |
| J11 | arma × mão | Pega em `PEGA_NO_OSSO`, Ø 37 em ±70 mm, ponteira no chão, topo até z 2,15 e cabeça com raio até 175 |
| J12 | faces escondidas | Só se apaga uma face se a peça que a cobre for do mesmo encaixe, ou se os 6 níveis a cobrirem. O corte atual (`apagar_invisiveis`: tronco acima de z 1,37, painel acima de 1,36 na frente e 1,34 atrás, avesso da mozeta acima de 1,37; o que a mozeta curta deixou à vista voltou) precisa ser refeito por encaixe |
| J13 | mão no idle | Na frente-esquerda, z 0,90 a 1,05, nada passa de 14 mm do cinto: a mão esquerda descansa na corda |
| J14 | campainha | Pende sempre a 72 mm à frente da haste, z 1,765 a 1,79. De z 1,62 a 1,79 a haste não engrossa: ali passa o sino |

**Encaixe vazio:** proponho mostrar o t1 (dúvida no fim).

## 5. Régua de leitura
Com a figura a 150 px, **1 px vale 12 mm**; a 200 px, 9 mm. Daí saem os mínimos:
- traço que precisa ler: **20 mm no pano, 12 mm em peça rígida acesa**, com 18 mm entre dois traços;
- runa e veio são **canais desenhados**: contínuos, de largura constante, ponta redonda. Nada de
  rede de rachaduras;
- divisa entre materiais sempre reta ou em curva lisa, coberta por friso. Nada de serrilha;
- nenhuma área preta sem friso ou quina clara em volta. Vale em dobro para o t6;
- a câmera olha de cima: alto do capuz, ombros, barra da saia e cabeça da arma levam o desenho
  principal; os pés levam o mínimo;
- **cabeça de arma: de 6 a 8 vezes a largura da haste, com um vazio de 40 mm ou mais dentro**. Sem o
  vazio, vira pirulito. Medida em preto chapado, de frente, de lado e de costas;
- **nada flutua em volta dele**, em nível nenhum. Toda luz fica dentro de uma peça ou pintada no pano.

**Luz.** O verde-azulado #3DFFC4 é dele, não do equipamento: olhos, veias, livro, tinteiro e órbitas
do crânio até o t4 (no t3, também o anel da última vértebra do cajado). O equipamento só acende no t5 (azul **#4FA8FF**) e no t6 (violeta
**#9A4DFF**), e lá a cor do nível precisa ocupar bem mais área que a verde. Os hex são os que se
veem; o teto do material fica com o setor de Materiais.

## 6. Os conjuntos, peça por peça

**As armas são uma família** (medidas em `cajado.md`, seção 5). A haste torta serve do t1 ao t5, o
gancho do sino é o mesmo nas seis e o crânio do abade entra no t3. Os contornos: placa quebrada (t1),
escada de velas (t2), curva com espinhos (t3), T com volutas (t4), torre acesa (t5), garra aberta (t6).
**O crânio também conta uma história:** no t3 a boca dele está atada; no t6 a tira arrebenta e ele fala.

### t1 Coveiro da Peste
Paleta: estopa #8A7F6C, burel #5F564A, remendo #3B3732, corda #7C705A, osso velho #B8A983,
madeira #584A3C, ferrugem fosca #5C4A40. Nada brilha.

| Peça | Forma e material | Leitura a 150 px |
|---|---|---|
| **Capuz** (c) | saco de estopa mais fofo (34 mm de volume), costura do meio à vista, um remendo de 110 × 90 no alto | cabeça redonda e clara com um remendo |
| **Avental** (c) | mozeta curta e quase sem prega (530 de largura na pose), 3 cortes largos de 70. Sem ombreira nem correia. O painel vira avental escuro: barra da frente em z 0,62, das costas em z 0,45, com bolso de 130 × 110. Nas costas, **5 vértebras grandes** (80 de largura, a cada 80) amarradas num cordão, sem sacro | ombro caído, avental curto, cinco ossos amarrados |
| **Mangas** (b) | sai a manga pendente e sai a braçadeira. Manga justa de burel, 4 tiras de estopa de 28 no antebraço esquerdo, faixa de estopa no direito | braços finos, o esquerdo listrado |
| **Hábito** (c) | saia curta e reta: barra em z 0,17, 570 de largura, 8 pregas rasas, 2 fendas laterais de 280 com a meia por baixo, 3 remendos de 130 × 160 | saia curta com os pés à mostra |
| **Pés** (b) | bota de pano de burel com só 3 tiras por pé e barbante no tornozelo | pé escuro com 3 listras |
| **Pá** (b) | haste torta de madeira crua, pega de barbante. Lâmina de madeira para cima, 200 × 300 × 18, com sapata de ferro de 62 na ponta e **o canto de fora quebrado** (60 × 45). Uma rachadura aberta de 14 × 130, costurada com corda. Topo em z 2,10. O sino pende de um cravo torto | pá de cova quebrada: diz o ofício |

**Riscos:** o pardo já foi rejeitado uma vez por parecer frade. Por isso o burel é cinza-terra, e o
avental escuro com os ossos sobe o contraste. A saia mais estreita pode ser furada pela perna no
`run-loop`: as fendas laterais existem para isso.

### t2 Copista do Ermo
Paleta: lã crua #7C776D, lã preta #26252B, linho #A69D88, couro #5A3A28, ferro negro, cera
#CFC4A4. Nada brilha. A lã sem tingir com escapulário e capuz pretos segue um hábito que existiu,
o dos cistercienses.

| Peça | Forma e material | Leitura a 150 px |
|---|---|---|
| **Capuz** (a) | capuz de lã preta, beirada de linho de 20 em volta do rosto | capuz preto com aro claro |
| **Escapulário** (b) | mozeta e painel pretos com contorno de linho de 20. Nos ombros, **uma peça de couro por lado (150 × 170 × 5) com 3 nervos de lombada** (14 de largura, 9 de altura), como o dorso de um códice. Correias e colchete ficam. 9 vértebras, sem sacro nem franja | bloco preto limpo com duas capas de couro |
| **Mangas** (b) | manga pendente de lã crua com barra preta de 30; punho de couro sem a grade de ferro, com a janela da veia | manga larga clara, punho de couro |
| **Hábito** (a) | lã crua com barra preta lisa de 70; corda preta | saia clara com barra preta: o contrário do t3 |
| **Pés** (b) | bota de pano preta, aba de sola de 9 e 2 correias de couro de 26 com fivela | pé preto com duas tiras |
| **Tenebrário** (b) | castiçal de ferro em triângulo, vazio no meio (330 de largura, barra de 14), com **5 velas de alturas diferentes**, todas apagadas (Ø 30; a do meio vai a z 2,14). No ofício de trevas elas se apagam uma a uma, como os irmãos. A do meio está inteira: é a dele. Da cinza das outras sai a tinta | escada de velas claras sobre ferro preto |

**Riscos:** mozeta, capuz e painel pretos juntos podem virar mancha; o contorno de linho e o couro
são obrigatórios. É o nível mais perto de "só pintura", então a ombreira precisa mesmo mudar.

### t3 Escrivão dos Mortos
O visual base. Medidas em `armadura-v3.md`, cores em `materiais.md`, cajado em `cajado.md`. Para
separar as peças, só três ajustes, todos invisíveis com o conjunto inteiro: a saia é cortada sob a corda, a túnica é cortada na cava e a
raiz da manga pendente sobe 50 mm por baixo da mozeta.

| Peça | O que é | Leitura a 150 px |
|---|---|---|
| **Capuz** (a) | capuz cinza-osso redondo, debrum preto | cabeça clara com a boca preta |
| **Escapulário** (a) | mozeta, túnica, painel com friso, 14 vértebras e sacro, 5 falanges, omoplatas com moldura de ferro, correias | ombreiras de osso e coluna inteira |
| **Mangas** (a) | manga pendente com friso, faixa de linho, braçadeira com grade | cortina de um lado, ferro do outro |
| **Hábito** (a) | saia de 14 pregas com faixa clara, corda | sino escuro com barra clara |
| **Pés** (a) | bota de linho com 6 tiras por pé | pé enfaixado |
| **Cajado** (nova) | **Báculo da Espinha:** haste torta com 3 nós e 41 talhos, pega de couro, ponteira feita da sapata da pá. Da virola de ferro brota uma curva de 11 vértebras que passa por cima do crânio do abade, de boca atada. A última é a do Tomé. Topo em z 2,14. Órbitas e anel do Tomé acesos em verde-azulado; sino num gancho de ferro | curva de espinhos com o crânio dentro e um vazio entre os dois |

**Riscos:** a divisão mexe em malhas prontas. A prova é o render do conjunto inteiro antes e depois do
corte, que deve sair igual. O cajado não pode lembrar gancho de pastor: fazer o teste da seção 4 do
`cajado.md`.

### t4 Relicário do Abade
Paleta: vinho #5A1E2A, vinho fundo #3A151E, preto-vinho #1C1519, ouro bordado #B08D45, ouro velho
#C29A4B (metal), cristal #DCE7E1, osso limpo #DACDA8. **Não brilha: reflete.** A ideia vem dos
relicários medievais: osso guardado atrás de cristal, com uma cédula de pergaminho com o nome do
santo. Para um copista que não quer esquecer nomes, é o tesouro certo.

| Peça | Forma e material | Leitura a 150 px |
|---|---|---|
| **Capuz** (b) | lã vinho; galão de ouro de 32 da testa à nuca, descendo até a costura da gola; aro rígido de ouro de 16 na aba; **broche de quatro lobos** Ø 52 atrás da cabeça, sobre o galão, em z 1,62, com cristal de 26 | risca de ouro no alto, vista de cima; um ponto de ouro nas costas |
| **Escapulário** (b) | mozeta vinho com galão de 36. **Ombreira em cúpula de 5 gomos** (145 × 170, 34 acima da mozeta) com janela de cristal de 66 × 46 e um osso dentro, mais 2 telhas de ouro. No lugar das correias, **medalhão em quatro lobos** Ø 86 no peito, com cristal e cédula. No painel preto, videira de iluminura em ouro: haste de 22, 5 pares de folhas de 42, contorno de 24. Nas costas, duas linhas de ouro de 20 ladeiam a coluna. Franja com capas de ouro | cúpulas de ouro, medalhão, trepadeira na faixa |
| **Mangas** (b) | galão de 52 na boca da manga vinho. No direito, **relicário de braço**: 118 de ouro com janela de cristal sobre a veia acesa. A relíquia é a mão dele, que está morrendo | barra de ouro na manga, antebraço dourado |
| **Hábito** (b) | saia vinho fundo, barra de 120 com a mesma videira, **14 ampolas de ouro e cristal** (34 × 52), uma na crista de cada prega em z 0,18; cordão de ouro com 2 borlas | barra larga de ouro com pontos que piscam |
| **Pés** (b) | bota vinho, biqueira de ouro de 72, argola de 24 no tornozelo | ponta de ouro a cada passo |
| **Báculo** (b) | báculo em **tau**, o T dos abades antigos: dois braços de ouro de 320 de ponta a ponta, que acabam em voluta com o olho vazio e um broto de videira. O crânio do abade fica no alto do T, com aro de ouro na testa (topo em z 2,14). Nó de ouro abaixo do sino, com 3 cristais. Simétrico, para não repetir o t3 | T de ouro com duas voltas e o crânio em cima |

**Riscos:** ouro sem ambiente para refletir vira marrom. A fita vermelha do livro some um pouco
sobre o vinho. Videira com folha menor que 40 vira ruído. As ampolas têm de seguir o ponto da saia
onde nascem, senão atravessam a prega. Cruz de braços iguais fica de fora do painel, para não
lembrar outro personagem.

### t5 Vigília das Almas
Paleta: mortalha azul #71859D, azul-noite #25324B, tinta azul #131A29, prata velha #B4BFCA (metal),
osso frio #B9C0BF, **luz #4FA8FF** com núcleo #C9E6FF. A ideia é a **lanterna dos mortos**, a torre
com luz no alto que marcava cemitérios medievais.

| Peça | Forma e material | O que brilha | Leitura a 150 px |
|---|---|---|---|
| **Capuz** (b) | mortalha azul; aro de prata de 28 em volta do rosto; **broche de prata** Ø 52 atrás da cabeça, em z 1,62 | canal de 12 no aro; 3 chamas de 24 no alto, a do meio com 210; uma gota de 24 × 34 no broche | rosto contornado de azul; um ponto azul nas costas, na linha da medula |
| **Escapulário** (b) | mozeta azul com arcada pintada (traço de 20). **Uma lanterna por ombro**: gaiola de prata Ø 76 × 90, 6 colunas de 12, telhado boleado, sobre base de prata, com 2 telhas. Correias azul-noite. Coluna de osso frio, sem franja | a chama das lanternas; no painel, um arco (traço de 24, 170 × 330) com uma chama dentro; a **medula de 26** entre as vértebras | uma luz em cada ombro e uma linha azul nas costas |
| **Mangas** (b) | manga azul; braçadeira de prata em arcada de 5 arcos | linha de 22 na boca da manga; luz entre os arcos, sem cobrir a janela da veia | argola de luz que balança no braço |
| **Hábito** (b) | saia azul-noite, corda prateada. Na barra, faixa clara de 62 com **uma arcada escura** (14 arcos, um por prega, traço de 20), a mesma da mozeta. Nada solto da saia | **uma chama por prega**, pintada no pano e nascida do seu arco (42 na base; 300 e 420 de altura, alternadas; 480 em 4 delas, dos lados) | fogo azul que sobe da barra, saindo de uma fila de arcos |
| **Pés** (b) | bota azul, aba de prata, argola | sola acesa, 13 de altura | contorno azul no chão |
| **Lanterna** (b) | torre Ø 250 com **5 fêmures de coluna, com capas de prata; falta a da frente**, e por ali aparece o crânio do abade. Telhado baixo e boleado, topo em z 2,15 | chama de 150 × 190 atrás do crânio; órbitas quase brancas; canal de 12 na haste | torre acesa com o crânio recortado |

**Riscos:** azul e verde-azulado são vizinhos. Se confundirem na tela, desça a luz verde do livro e
do tinteiro para metade quando houver peça t5, sem trocar a cor. A lanterna do ombro é a peça que
mais fica perto da cabeça: respeitar J3. Muita luz junta vira borrão; no máximo 5% da figura acesa.

### t6 Silêncio do Abismo
Paleta: negro #16131B, negro médio #29242F, **friso #574D68**, roxo fundo #2C1A48, osso negro
#342E3B com quina #6D6280, ferro #7A738C (metal), **luz #9A4DFF** com núcleo #E0C4FF. Aqui ele virou
o que teme. Continua relicário e assombração: nenhuma chapa de cavaleiro, nenhum espinho.

| Peça | Forma e material | O que brilha | Leitura a 150 px |
|---|---|---|---|
| **Capuz** (b) | negro médio com friso de 22 na aba. Atrás da cabeça, um **nimbo partido**: arco de ferro de 250°, raio de 160, 34 de largura, inclinado 20° para trás. A abertura fica embaixo, para a nuca dobrar, e **girada 25° para a esquerda dele**: uma ponta desce mais que a outra. É a auréola de santo que não fechou | canal de 14 na face da frente do nimbo | arco violeta 70 mm acima do capuz |
| **Costelas** (b) | mozeta com friso de 30. **3 pares de costelas abertas** atrás dos ombros: seção de 28 × 16, pontas redondas, até 340 do eixo e z 1,50, 40 afastadas da mozeta, em duas hastes de ferro, uma de cada lado da coluna, que param em z 1,38 (abaixo da nuca livre, J2). Omoplatas t3 em osso negro com a borda de baixo lisa. Coluna de osso negro | canal de 12 nas costelas, 14 na crista das omoplatas, medula de 30; na frente, o **sinal do Liber**: círculo Ø 170 com cruz e um fio que desce até a barra (traço de 22) | seis costelas abertas com fio violeta |
| **Mangas** (b) | manga negra com friso de 30. No antebraço direito, uma **mão de osso negro que o segura** (125, dedos de 14): o irmão que pede para ir embora | o avesso da manga em degradê de 160 para dentro; fio de 12 entre os dedos | a boca da manga vira um buraco violeta |
| **Hábito** (c) | saia de duas folhas. A de fora é negra, abre só para os lados até 820, com friso de 30 e **6 fendas** de 475 de altura e 75 na barra (±45°, ±105°, ±140°). A de dentro é a saia t3 aparada, roxa | a folha de dentro, da barra para cima, em 400 | saia larga com seis riscas violeta |
| **Pés** (b) | bota negra, 3 ossos no peito do pé, argola | 2 canais de 12 entre os ossos | duas riscas violeta |
| **Voz** (b) | a haste inteira virou coluna de osso negro. No alto, **6 costelas abrem em garra**, de alturas desiguais (z 1,98 a 2,145), uma partida, e não se fecham. No meio, o crânio do abade **de boca aberta** (26), com a tira do queixo arrebentada: o que ele teme ouvir | canal de 14 por dentro de cada costela; órbitas e boca | garra violeta aberta para cima, com o crânio gritando dentro |

**Riscos:** mancha preta. O friso roxo-cinza e a quina clara do osso são obrigatórios em toda peça;
teste em cinza sobre fundo escuro. As costelas podem tocar a manga esquerda, que já passa pelas
costas no `run-loop`: medir ali primeiro. O nimbo precisa de folga do capuz com a cabeça inclinada.

## 7. Triângulos
O modelo atual tem 82 582. Os tetos abaixo somam 100 mil, então **qualquer mistura cabe**.

| Corpo base | Capuz | Escapulário | Mangas | Hábito | Pés | Arma | Total |
|---|---|---|---|---|---|---|---|
| 29 000 | 11 000 | 25 000 | 10 000 | 13 000 | 5 000 | 7 000 | **100 000** |

São limites de projeto, repartidos a partir da contagem atual; a divisão real só se mede depois do
corte por encaixe. Os ossos do esqueleto não mudam: nenhuma peça pede osso novo.

## 8. Ordem de produção
1. **Fechar o t3** (capuz sem cauda, capa curta, cajado novo), separar nos 6 encaixes e aplicar o
   gabarito. Prova: o conjunto inteiro sai igual antes e depois do corte.
2. **t1**, que tem quase todo o pano novo e testa a mistura com mozeta pequena e saia curta.
3. **t6**, o outro extremo: peças que mais avançam e a saia mais larga.
4. **Teste de mistura t1 × t3 × t6** em `idle-loop`, `walk-loop`, `run-loop` e `cast`, com folgas em
   mm, e uma prancha a 150 px. Se passar aqui, o gabarito está certo para o resto.
5. **t4**, depois **t5** (a lanterna do ombro usa a mesma base da cúpula).
6. **t2** por último: é o mais barato, quase só pintura.
7. Conferir as 36 contra o gabarito e fazer a versão leve.

Em cada conjunto: arma e ombros primeiro, porque é o que lê de longe; pés por último.

## 9. Dúvidas para o Diretor
1. **Encaixe vazio existe no jogo?** Propus mostrar o t1. Se o herói puder ficar sem peça, falta
   desenhar uma roupa de baixo.
2. **Pá e castiçal no lugar do crânio** (t1 e t2): o roteiro põe o crânio do abade no cajado. Aqui ele
   só aparece do t3 em diante, para a escada ter para onde subir. Precisa do seu aval.
3. **Azul do t5 e violeta do t6:** escolhi os hex. Se os outros heróis já têm valores fixos, uso os
   deles, porque o jogador reconhece raridade pela cor.
4. **Nimbo atrás da cabeça** (t6): o gosto registrado é "nada de ponta no alto da cabeça". O arco é
   liso e fica atrás, mas passa 70 mm do capuz. Vale mostrar em imagem antes de modelar.

## Fontes
- Relicários com janela de cristal e cédula com o nome do santo: [V&A, relicário](https://collections.vam.ac.uk/item/O110474/reliquary-unknown) e [The Met, relíquias e relicários](https://www.metmuseum.org/en/essays/relics-and-reliquaries-in-medieval-christianity)
- Lanterna dos mortos: [Lanterns of the Dead](https://en.wikipedia.org/wiki/Lanterns_of_the_Dead)
- Armas da família nova (báculos, tau, tenebrário, sino, pá): `referencias.md`, seção "Cajado"
- Hábito cisterciense de lã sem tingir: [Universidade de Sheffield, Cistercians in Yorkshire](https://www.dhi.ac.uk/cistercians/cistercian_life/monastic_life/clothing/index.php)

As referências deram vocabulário. Nenhuma peça foi copiada de jogo ou de outro personagem.
