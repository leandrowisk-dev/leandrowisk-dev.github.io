# Lacaio do Ermo — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. As
medidas de pose e de tela são **calculadas**; o Modelador confirma no render.

## Conceito visual
**"Um morto agasalhado."** É um esqueleto de trabalhador com uma capa de junco que alguém trançou para ele não passar frio.
De cima, vê-se um disco claro com um crânio no meio e um risco de luz: é do Venâncio. Para a vila, é o inimigo.

## 1. Leitura de cima e de longe
**Silhueta:** cogumelo. Em cima, um disco largo; embaixo, bacia estreita e duas pernas finas; na diagonal, a roçadoura.
Elemento marcante: o disco de junco com o risco aceso no centro.

| Medida | Lacaio | Venâncio |
|---|---|---|
| Altura ereta | **1,62 m** (7,5 cabeças de 0,215) | 1,72 m |
| Topo na pose parada | crânio a ~1,55 m | capuz a ~1,65 m, cajado a 2,15 m |
| Largura em cima | capa de **0,66 m** (1,67 × os ombros, de 0,395) e 0,51 m de fundo | mozeta de ~0,58 m, com capuz e ombreiras por cima |
| Largura embaixo | pés afastados 0,42 m, com **vão entre as pernas** | saia fechada de 0,74 m |

**O que se vê com a câmera a 52°** (projeção sem perspectiva; a figura ocupa ~1,07 m de altura de tela):

| Parte | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Disco da capa | 40 × 25 px | 62 × 39 px | nada mais salva a leitura |
| Crânio | 8 px de largura | 13 px | escurecer o anel de linho em volta |
| Risco aceso | 2,4 px de largura, ~12 de comprimento | 3,8 px | alargar até 46 mm, sem subir a emissão |
| Lâmina | até 20 px | até 32 px | girar a roçadoura para fora do disco |
| Fêmur e tíbia | 2 px | 3 px | não engrossar mais: é secundário |

Na mesma escala o Venâncio tem ~78 px sem o cajado, contra 64 do lacaio.

**Em um segundo:**
| Pergunta | Esqueleto inimigo comum | Lacaio | Venâncio |
|---|---|---|---|
| Forma vista de cima | ombros e costelas estreitos, braços abertos | disco redondo claro | capuz e mozeta sobre uma saia larga e escura |
| Luz | nenhuma, ou olhos | **um traço** no alto da cabeça | olhos, crânio do cajado, livro |
| Arma | erguida | baixa, na diagonal | cajado vertical, mais alto que ele |
| Embaixo | pernas | pernas, com vão | saia, sem vão |

**Escala de valor** (luminância linear da cor pintada; o piso escuro fica entre 0,03 e 0,05):
| Peça | Valor | Contra o vizinho |
|---|---|---|
| Osso | claro, 0,52 | 2 × a capa, 4 × o linho, mais de 10 × o piso |
| Junco | médio-claro, 0,26 | 5 × o piso ou mais: o disco salta |
| Linho | médio-escuro, 0,13 | **anel escuro** entre crânio e capa, e faixa escura sobre as costelas |
| Madeira | escuro quente, 0,11 | separa do osso da mão |
| Ferro | médio, 0,26 na lâmina (encaixe escuro, 0,04), com fio mais claro | 5 × o piso: a lâmina inteira aparece, não só o fio |
| Linha e contorno do risco | preto, 0,014 | faz o verde aparecer sobre o osso claro |

**Risco:** faixa acesa de **40** de largura, com 8 de tinta preta de cada lado (56 no total), pelo meio do crânio. Vai de 25
acima da glabela a 20 acima da saliência da nuca (~275 de arco). É pincelada: borda com ±2 de variação e pontas redondas. Sem a
borda preta, verde claro sobre marfim some. Órbitas: fundo preto e uma luz de Ø 16 no fundo, com **35%** da força.

## 2. Capa de junco
**Tudo opaco, nas duas versões. Nenhum alfa, nem recorte.** A beirada irregular é cortada na malha.

### Forma (de pé, braços baixos)
| Linha | Raio lado / frente / costas | z lado / frente / costas |
|---|---|---|
| Gola | 75 / 75 / 75 | 1385 / 1345 / 1385 |
| Quebra do ombro | 215 / 150 / 165 | 1335 / 1300 / 1330 |
| Beirada da camada de cima | 285 / 205 / 235 | 1185 / 1175 / 1165 |
| Beirada da camada de baixo | 330 / 240 / 270 | **1045** / 1075 / 1065 |

- O cotovelo fica em z 1015: a beirada para logo acima dele.
- Comprimento da gola à beirada, pelo lado: **460**. Camada de cima: **315**. Aparecem 145 da de baixo.
- **Abertura da frente em V invertido:** fechada sob o nó e com 180 na beirada (±18°). Mostra as costelas 6 a 10 e a ponta do
  esterno.
- **Dois cortes escondidos** na camada de baixo, a ±115° da frente (atrás do braço), de 185 de altura, da beirada até 40 por
  baixo da camada de cima. Em repouso as bordas se sobrepõem 30.

### Construção
1. **Feixes.** 22 em cima e 26 embaixo, de 60 a 80 de largura na beirada, com ±10% de diferença entre vizinhos. Cada feixe tem
   uma crista e um vale (2 colunas de malha), com 9 de altura no meio e 5 perto da gola. O vale já nasce escuro na cor.
2. **Amarração.** Faixas de junco torcido em 3 fios, com 14 de largura e 5 de relevo, a **110, 215 e 385** da gola. O feixe
   afina 4 em cada faixa e estufa 8 entre elas. **É esse aperta e estufa que dá peso e mostra que foi trançada.**
3. **Gola.** Rolo trançado de 22 de altura por 16, meio coberto pelo linho.
4. **Espessura.** 18 na gola, 12 no corpo, 8 na beirada, com parede e lado de dentro. Na beirada, a camada de cima flutua 22
   sobre a de baixo para fazer sombra.
5. **Beirada cortada.** Cada feixe acaba em 3 línguas (2 na leve), com fendas de 20 a 60. O comprimento varia ±20 entre
   línguas e no máximo ±35 no total. Ponta em **corte reto e oblíquo, de faca**, com 8 de largura ou mais.
6. **Talos soltos.** 20 na cheia, nenhum na leve. Saem até 30 além da beirada e no máximo 12° fora da queda.

**Não vira saia de havaiana:** da última amarração até a ponta livre são no máximo 100. **Não vira ouriço:** toda ponta segue a
superfície, com no máximo 8° para fora; nenhuma aponta para cima ou para o lado. **Não vira cone de plástico:** o contorno tem
quebra no ombro, estufa entre as faixas, e a beirada não é um círculo perfeito.

### Textura
Seis tiras de feixe no atlas (3 de cima, 3 de baixo, de ~110 × 330 px), repetidas e espelhadas, sem duas iguais lado a lado. A
sombra da camada de cima sobre a de baixo vai pintada nas tiras de baixo: -45% junto dela, sumindo em 40. Ficam só na textura:
talos de 3 a 5 de largura, nós da amarração e um talo mais claro ou mais escuro a cada 6 a 8.

### Como não furar na roçada
- Os painéis laterais (de ±18° a ±115°) seguem `sec_capa_E` e `sec_capa_D`, com pivô **na junta do ombro**. Cada um copia o
  balanço do braço, sem a torção: `ângulo do painel = o maior entre o de repouso e o do braço`. Como pivô e ângulo são os mesmos,
  a folga não muda.
- **Folga entre úmero e lado de dentro: 25 a 35 em repouso, nunca menos de 12.** Folga sobre costelas, omoplata e linho: 15.
- Limites do braço: 50° para o lado e 60° para a frente. O resto do alcance vem da bacia, dos ombros e do cotovelo.
- **O que abre:** o V da frente (até 320) e os dois cortes de trás (até 90, sempre cobertos pela camada de cima). A camada de
  cima não tem corte: estica num trecho de ~160, entre 100° e 135°.
- O antebraço sai sempre **por baixo** da beirada ou pelo V. Nunca atravessa o painel.

## 3. Esqueleto
Esqueleto do Venâncio **× 0,942**. Se junta e osso discordarem, o osso cede, em até 3%.

| Altura, de pé | z | Osso | Medida |
|---|---|---|---|
| Topo do crânio / queixo | 1620 / 1405 | Crânio | 185 fundo × 142 largo × 215 alto com mandíbula |
| Junta do ombro (x ±165) | 1300 | Úmero | 300, haste Ø 25, cotovelo 60 |
| Ponta do esterno | 1165 | Rádio / ulna | 230 / 250, hastes Ø 15, vão de 12 entre elas |
| Última costela presa | 1030 | Mão | 180 × 78 |
| Crista da bacia | 970 | Caixa torácica | 265 largo × 190 fundo |
| Junta do quadril (x ±88) | 860 | Bacia | 270 largo × 210 alto; sacro 105 × 110 |
| Joelho | 455 | Fêmur | 435, haste Ø 32, cabeça Ø 46, joelho 80 |
| Tornozelo | 75 | Tíbia / fíbula | 355 / 345, hastes Ø 33 / 13, platô 74 |
| Cotovelo / punho | 1015 / 785 | Pé | 235 × 85 |

As hastes estão ~15% mais grossas que o real, só para não sumirem de longe. Cabeças e juntas são reais.

**Caprichar (aparece):**
- **Crânio:** caixa ovalada, mais larga atrás; linha da têmpora; arco da bochecha **solto**, com vão; órbitas quadradas de 40 ×
  34, caídas para fora; nariz em pera; mandíbula em U com ângulo. **Boca fechada:** os dentes são uma faixa só, com relevo na
  textura, sem vão entre as arcadas.
- **Bacia:** asas do ilíaco abertas e finas (8 na borda), encaixe do fêmur, furos embaixo **vazados**, sacro curvo. É o osso que
  mais denuncia tubo.
- **Joelho e fêmur:** dois côndilos atrás, colo do fêmur a ~125°, haste curvada para a frente (~10 de flecha), patela solta.
- **Canela:** tíbia **triangular**, com a crista na frente, e fíbula fina ao lado.
- **Mãos:** punho num bloco só com relevo, 5 metacarpos separados, 14 falanges de cintura fina.
- **Pés:** calcanhar que sai para trás, arco de verdade por dentro, 5 metatarsos em leque.
- **Coluna, da T9 à L5:** corpo, espinho e processos dos lados. Vista de trás, abaixo da capa.

**Cortar (a capa sempre esconde):** clavículas, omoplatas, manúbrio, costelas 1 a 5 e vértebras T1 a T8. O úmero da cheia tem
cabeça simples; na leve começa no meio da haste. O lado de dentro da capa é escuro e fecha a vista pelo V.

**Como fica junto sem carne**
- Encaixe real: a cabeça do fêmur entra 60% na bacia, o cotovelo abraça, o joelho apoia nos dois côndilos.
- **Vão máximo de 1,5 em qualquer junta, em todas as animações.** Um osso pode entrar até 4 no outro no lado escondido.
- **Nenhum ligamento de carne.** Só cartilagem seca, pintada em osso mais escuro (#9A8C6C): discos da coluna, ponta das costelas
  e púbis. Na malha ela é parte do próprio osso.
- **Um só conserto:** no meio do antebraço esquerdo, 14 voltas de linha preta em **90** de comprimento, abraçando rádio e ulna
  (oval de 46 × 30), com uma ponta de 12.
- Nada aceso nas juntas.

## 4. Roçadoura
Comprimento total: **1640**. Posições medidas ao longo do cabo, a partir da ponta de baixo.

| Parte | Onde | Forma |
|---|---|---|
| Cabo | 0 a 1280 (os 90 finais dentro do encaixe) | madeira, oval de 34 × 30; dois nós; curva leve de 12 no comprimento. Vai do chão ao queixo |
| Encaixe | 1190 a 1300 | tubo de ferro dobrado, Ø 42 a 36, com a emenda aberta de 3 à mostra e um cravo |
| Lâmina | 1300 a 1640 | **continua a linha do cabo**. Largura 62 na base, 70 no meio, 45 antes da ponta |
| Curva | últimos 130 | raio de 95 por dentro; o bico sai **78** para a frente e fecha a ~70° |
| Espessura | — | 7 nas costas, 1,5 no fio |
| Gancho | costas da lâmina, a 95 do encaixe | 48 de comprimento, sai **26**, ponta rombuda virada para o cabo |
| Fio gasto | lado da curva | faixa clara de 9, com 2 dentes rasos de até 3 |

**Mãos** (centro da palma, medido da ponta do cabo):
| Pose | Esquerda | Direita |
|---|---|---|
| Parado | 1020 | 1160 (quase juntas, no descanso) |
| Andar, correr | 400 | 950 |
| Roçada | 300 | 780 |

**Por que não confunde**
- **Gadanha:** a lâmina dela sai de lado e é longa. Esta segue o cabo, é larga e só dobra no bico.
- **Alabarda:** não tem espigão na ponta nem machado, e o gancho tem menos da metade da largura da lâmina.
- **Cajado:** nunca fica na vertical nem passa da linha dos ombros. O cabo é liso, sem enfeite nem luz.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `junco` | #928C78 | dominante: a capa | cinza de cera e chuva, a mozeta do dono em palha |
| `osso` | #CBBE9C | secundária: o esqueleto | o mesmo osso das relíquias do Venâncio |
| `cinza_mortalha` | #66635E | linho | a mesma mortalha do dono |
| `madeira` | #6B5A47 | cabo | o único tom quente: a vida de antes |
| `ferro` | #8A8C90 | lâmina, encaixe, gancho | o mesmo ferro do dono |
| `tinta_preta` | #1F1E24 | linha, contorno do risco, fundo das órbitas | tinta e linha de encadernar |
| `espectral` | #3DFFC4 | **acento único**: o risco | o nome que falta |
| `olhos` | #3DFFC4 | luz das órbitas, 35% da força | a mesma luz, mais longe |

Não há `pele`: ele não tem carne. As cores novas são só `junco` e `madeira`.

| Material | Cores pintadas | Rugosidade | Relevo | Desgaste e terra |
|---|---|---|---|---|
| **Junco** | crista #A39C86, meio #928C78, vale #4E4A3F, dentro #3C3930, amarração #6E6857, ponta cortada #B8B096 | 0,88; crista 0,78; especular baixo | talos ao longo da queda, 1,5 | descorado no alto dos ombros; -10% nos últimos 25 da beirada. **Sem lama** |
| **Osso** | #CBBE9C; quina +8%; fundo #8E8060; ponta porosa #B3A482 | 0,70; quina 0,58; ponta 0,82 | poro fino 0,3; suturas do crânio 0,8 | no máximo 1 rachadura por osso longo. Abaixo do joelho escurece até ×0,85. Terra só na sola e nos dedos dos pés, até 40 |
| **Linho** | #66635E; dobra #45433F; borda #7A766F | 0,95; especular baixo | trama de 2 a 3, a 30% | bainha com pesponto; ponta desfiada em 10. Limpo |
| **Ferro** | corpo #8A8C90, fio #A9ABAE, encaixe #3A3B3F | corpo 0,30 a 0,40; fio 0,15 a 0,24; carepa 0,75 | martelado raso 0,6 | metal no corpo e no fio; carepa preta (não metal) em ~35%, perto do encaixe. Ferrugem mínima, só na emenda |
| **Madeira** | #6B5A47; veio #4A3D30; pega #7F6C55 | 0,82; pega **0,55** | veio ao longo, 0,6 | lustrosa de 250 a 1200, onde as mãos correm. Terra seca nos 60 de baixo |
| **Linha** | #1F1E24; brilho #35333A | 0,60 (encerada) | voltas de 2,5 | nenhum |
| **Luz** | risco 100%, órbitas 35% | 0,5 | nenhum | força **1,0** (0,6 com ACES); acima de 1,5 o verde vira ciano. Não ilumina a capa mais que ~0,2 |

**Separação entre vizinhos:** crânio claro, linho escuro, capa média. Costela clara, linho escuro. Mão clara, madeira escura.
Osso fosco, pega lustrosa, fio metálico. São 6 superfícies que não brilham igual: é o que evita o plástico.

**Atlas:** junco 35%, demais ossos 26%, crânio 14%, linho 7%, ferro 7%, madeira 5%, margens 6%. Mapas: cor, normal, rugosidade
com metal e oclusão, emissão. 1024 na cheia, 512 na leve. A cor vai pronta na textura, com o fator branco.

## 6. Orçamento de triângulos
| Peça | Cheia | Leve | O que muda na leve |
|---|---|---|---|
| Capa | 3 400 | 1 200 | 16 + 20 feixes, 2 línguas por feixe, sem talos soltos |
| Crânio e mandíbula | 1 200 | 420 | órbitas rasas, arco da bochecha fechado |
| Pescoço | 100 | 24 | um prisma |
| Costelas 6 a 12 e esterno | 720 | 240 | 5 pares com 3 lados |
| Coluna T9 a L5 | 460 | 140 | peça contínua com espinhos |
| Bacia e sacro | 760 | 260 | furos ainda vazados |
| Fêmures e patelas | 500 | 160 | patela junto da tíbia |
| Tíbias e fíbulas | 460 | 160 | |
| Pés | 800 | 180 | dedos em bloco |
| Úmeros | 180 | 48 | só a metade de baixo |
| Rádios e ulnas | 360 | 120 | |
| Linha do antebraço | 80 | 0 | só textura |
| Mãos | 1 040 | 260 | polegar e dois blocos de dedos |
| Linho | 420 | 140 | nó simples |
| Roçadoura | 820 | 300 | cabo de 6 lados, sem cravo |
| **Soma** | **11 300** | **3 652** | |
| **Teto / reserva** | **12 000** / 700 | **4 000** / 348 | |

Conta da capa cheia: folhas de fora 944, de dentro 296, línguas 1 440 (48 feixes × 3 × 10), amarrações 280, gola 144, talos 240 =
3 344. Se sobrar reserva, ela vai para a beirada da capa.

## 7. Rig
52 ossos Mixamo, com os mesmos nomes do Venâncio, e **6 extras** (58). As duas versões usam o mesmo esqueleto.

| Extra | Pai | Pivô (x, y, z) | Função |
|---|---|---|---|
| `sec_capa` | `Spine2` | 0, 0, 1385 | gola e topo; permite a capa cair **depois** dos ossos |
| `sec_capa_E`, `sec_capa_D` | `sec_capa` | ±165, 0, 1300 | painéis; copiam o braço, sem mola. Até 60° |
| `sec_capa_T` | `sec_capa` | 0, 95, 1290 | costas; mola leve: ±18° andando, até 35° correndo |
| `sec_linho` | `sec_capa` | 0, -105, 1325 | as duas pontas; mola de ±12° |
| `sec_arma` | `RightHand` | centro da palma | a mão corre pelo cabo; na morte a ferramenta cai solta |

**Pesos da capa** (distância a partir da gola): até 110, só `sec_capa`; de 110 a 190 passa para o painel; dali à beirada, 100%
do painel. Até 2 influências por vértice. As regras vão **assadas** nas animações.

**Ilhas soltas, cada uma 100% em um só osso** (nunca misturar, ou o osso entorta):
| Osso | Ilha |
|---|---|
| `Head` / `Neck` | crânio com mandíbula / pescoço |
| `Spine2` / `Spine1` / `Spine` | costelas, esterno e T9 a T11 / T12 a L2 / L3 a L5 |
| `Hips` | bacia e sacro |
| `Arm` / `ForeArm` (cada lado) | úmero / rádio e ulna; no esquerdo, com a linha |
| `Hand` e dedos (cada lado) | punho e metacarpos / cada falange no seu dedo |
| `UpLeg` / `Leg` (cada lado) | fêmur / tíbia, fíbula e patela |
| `Foot` / `ToeBase` (cada lado) | calcanhar ao metatarso / dedos |
| `sec_arma` | roçadoura inteira |

Toda ilha precisa ser **fechada nas pontas**, porque na morte as juntas aparecem. A exceção é o alto da caixa torácica, que cai com
o corte para baixo e fica sob a capa. Punho: no máximo ±35° de torção contra o antebraço, senão abre vão.

## 8. Poses
**Apresentação = parado.** Tronco 14° à frente, cabeça um pouco baixa, joelhos em ~26° e pés a 420 um do outro. **Não mais fundo
que isso:** o diretor não gosta de guarda agachada. A altura cai só ~70.

Roçadoura: ponta do cabo no chão em **(+680, -240, 0)**, subindo para a direita dele a **46°** (±3°), com o bico virado para a frente.
A ponta da lâmina fica em (-460, -240, **1180**), abaixo dos ombros (~1250). Palmas em (-30, -240, 735) e (-125, -240, 835).
Os ângulos de braço no `design.json` são só o ponto de partida: **o que vale são estes alvos**. O braço esquerdo fica quase
esticado (sobram ~28 de alcance).

| Animação | Quadro-chave da forma |
|---|---|
| **Nascer** | 13 a 28: só o alto do crânio rente ao chão, com o risco aceso. 39 a 47: sobe a capa **fechada** (painéis e costas -16°), com ~0,50 m de largura e até z 0,45, o crânio afundado na gola: é a touça. 48: os painéis abrem ao repouso e **viram ombros** (0,66 m); a mão crava o cabo. 62: de pé, apoiado. Até 90: um giro de ombros, com a capa atrasada 3 a 5 quadros |
| **Andar** | capa quase firme; pé a ~90 do chão; vão entre as pernas visível |
| **Correr** | tronco a ~25°; roçadoura atravessada, lâmina a ~0,7 m do chão; `sec_capa_T` a 30–35°, mostrando a coluna |
| **Ataque** | lâmina entre z 350 e 500, arco de ~150° centrado à frente, raio de ~1,3 m. Painel direito a 50°, V aberto a 320. O gancho volta sem girar o cabo |
| **Dano** | gola desce 40, ombros sobem, crânio some até o linho (topo a ~1,38 m). De cima ainda é disco inteiro, com o risco no meio |
| **Morte** | pés, joelhos, bacia, costelas e braços descem no lugar, num raio de 0,45 m. A capa cai por último e abre +28° (±4°): montinho de ~0,90 m de largura e ~0,25 de altura. O crânio fica **sob o furo da gola**, tapando-o, até o risco apagar. Fora da capa, no máximo 150 de pé ou mão, e a roçadoura |

Apagar o risco é um número no material (força da emissão, de 1 a 0): **quem faz é o jogo**, não o arquivo de animação.

## Âncoras do roteiro → solução visual
| # | Âncora | Solução | Motivo |
|---|---|---|---|
| 1 | Capa de junco redonda | disco de 0,66 m, 2 camadas, 48 feixes amarrados, beirada cortada na malha | agasalho de trabalhador |
| 2 | Risco e órbitas | 40 mm aceso com borda preta; órbitas a 35% | um traço de luz |
| 3 | Roçadoura | 1,64 m, lâmina na linha do cabo, bico de 78, gancho de 26 | ferramenta baixa |
| 4 | Tira de linho | 70 de largura, dobrada a 45 na gola; nó de 55 × 45 × 30; pontas de 420 e 370, até z ~920, a 25 das costelas | cuidado |
| 5 | Osso limpo com um conserto | marfim liso, 90 de linha preta no antebraço esquerdo | osso inteiro, boca fechada |
| 6 | Postura de trabalho | joelhos a 26°, pés afastados, lâmina a 1,18 m | dever, não ameaça |

## Notas para o Modelador
**Essencial, nesta ordem:** disco com amarração e beirada; risco com borda preta; contorno da lâmina; bacia e vão entre as pernas;
anel escuro de linho.

**Pode simplificar:** falanges, vértebras, dentes, avesso da capa.

**Não incluir:** capucho, almas, chamas, partículas, runas, elmo, armadura, escudo, sangue, terra na capa, boca aberta, dentes
de serra na beirada, luz nas juntas.

**Teste antes de entregar:** render a 52° sobre piso #2A2D38, reduzido a 100 e a 64 px, ao lado do Venâncio. O disco, o risco e a
lâmina têm de aparecer nos três ângulos (frente, lado, costas). De costas, a lâmina pode ficar parte atrás do disco.

**T-pose:** a capa é modelada em repouso, com os painéis baixos. Em T, o braço os atravessaria: suba os painéis 70° só no `tpose.png`.
