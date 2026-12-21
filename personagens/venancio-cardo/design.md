# Venâncio Cardo — Design

## Conceito visual
**"Um monge que virou ossário ambulante, e a única luz dele é a dos mortos."**
Venâncio ainda se veste de beneditino, mas o hábito apodreceu até ficar quase
preto. Ele carrega no corpo os ossos dos irmãos que não libertou e leva no alto
do cajado o crânio do Abade Ourique, o único juiz que ele teme. Do capuz em ponta
só saem dois olhos acesos. Toda a magia aparece numa cor só, um verde-azulado
espectral: está nos olhos dele, nas órbitas do crânio, no livro, no tinteiro, nas
veias da mão que escreve e nas almas que o rodeiam. O vermelho da rubrica é o único
calor que sobrou do copista.

O corpo é **anatômico e ereto em T-pose** (padrão do estúdio: humano realista,
esqueleto Mixamo). A curvatura e o gesto de chamar os mortos ficam na
`pose_apresentacao`, não na malha.

## Silhueta
- **Forma base: triângulo alto e escuro com o topo em ponta.** O capuz termina numa
  ponta, a mozeta esfarrapada alarga os ombros (~0,56 m de ponta a ponta, mais largos
  que o quadril) e o hábito abre do quadril até uma barra em tiras. Na pose, o tronco
  se curva ~22° para a frente. É a curvatura do copista, agora inclinada sobre as
  covas.
- **Elemento marcante: o cajado reto com um crânio no topo.** Do lado direito dele
  (-X) sobe uma linha quase vertical que termina, ~25 cm acima da ponta do capuz,
  numa forma redonda de crânio. Embaixo do queixo do crânio pende a campainha de
  ferro. Do outro lado, o **braço esquerdo sai estendido para o lado e para a
  frente**, quase na horizontal, com o punho caído, os dedos abertos em garra e uma
  alma subindo sob a palma. Em preto chapado
  sobram cinco sinais: ponta do capuz, ombros serrilhados, cajado com crânio, barra
  serrilhada e mão que chama. É a combinação que as referências repetem (ver
  `referencias.md`).
- **Assimetria:** cajado e crânio do lado direito, com o tinteiro na frente-direita
  do cinto e o crânio pequeno na lateral do quadril direito; braço estendido e Livro
  dos Defuntos do lado esquerdo; manga direita rasgada (antebraço necrosado à mostra) e
  manga esquerda longa em farrapos.
- **Proporções:** anatomia real, ~7,5 cabeças (cabeça ~0,23 m). O homem é magro e
  seco, com ombros e quadril estreitos. A largura de cima vem da mozeta.

### Altura (`altura_m` = 1,72)
Venâncio mede 1,72 m ereto, em T-pose, do calcanhar ao topo do crânio, que é a
altura do objeto `corpo`. Capuz, cajado e almas não entram na conta. Na pose de
apresentação, o topo do crânio fica em ~1,60 m, a ponta do capuz em ~1,76 m e o
topo do crânio do abade em ~2,01 m.

## Rosto e corpo
- **Corpo (macros):** masculino (`gender` 1,0), ~50 anos (`age` 0,69), magro e gasto
  (`muscle` 0,3, `weight` 0,25), ibérico (`race` caucasian 0,9).
- **Pele cinzenta** (`pele` #8C8580): apagada, sem rosado, quase sem sangue. Aparece
  no rosto, no pescoço e na mão esquerda. Sob a luz verde-azulada fica com cara de
  cera.
- **Rosto encovado (alvos):** bochechas e têmporas fundas, maçãs salientes, cabeça
  sem gordura, olheiras fundas, sobrancelhas baixando para o centro (cenho duro),
  cantos da boca caídos e nariz longo e fino com o dorso marcado. Tem **barba
  grisalha rala** por fazer (`cinza_mortalha`). Na sombra do capuz aparecem só a ponta
  do nariz, a barba, o queixo e os olhos.
- **Olhos acesos** (`olhos` #B4FFE8, emissão 16): os globos oculares inteiros
  brilham com o núcleo claro da cor espectral e são o ponto mais aceso do rosto. São dois pontos de luz dentro do forro preto
  do capuz, e mostram que a luz dos mortos já mora nele.
- **Mão e antebraço direitos necrosados até o cotovelo** (`necrose` #5B6C7E), em
  cinza-azulado frio. As **veias acesas** (`espectral`) sobem do dorso da mão pelo
  antebraço, e as **pontas dos dedos são pretas** (`tinta_preta`), como tinta seca.
  A manga direita está rasgada acima do cotovelo para mostrar tudo isso. Não há
  ferida, carne nem deformação, só cor, frio e luz.
- **Mão esquerda viva:** pele do corpo, com as pontas do polegar, do indicador e do
  médio manchadas de tinta. É a mão que chama os mortos. As duas mãos contam a
  história pelo contraste.
- **Cabelo:** a tonsura fica escondida pelo capuz e não é modelada.

## Roupas e acessórios
| Peça | Forma | Material | Cor (paleta) | Técnica (osso) | Função na história |
|---|---|---|---|---|---|
| Hábito (tronco) | acompanha o tronco; braço esquerdo até o punho e direito até o cotovelo | lã podre | `habito` | casca | ele ainda se veste de monge |
| Hábito (saia) | abre do quadril até a barra, com 14–18 tiras irregulares e rasgos laterais | lã | `habito` | vestir (pesos suavizados) | dois anos de covas e ruínas; as tiras deixam as pernas andarem |
| Manga esquerda | larga, até o punho, com farrapos pendendo | lã | `habito` | vestir | a mão viva sai do escuro |
| Manga direita | rasgada acima do cotovelo, com farrapos curtos | lã | `habito` | vestir | expõe o antebraço necrosado |
| Meias | justas nas pernas | lã | `habito` | casca | nenhuma pele aparece ao andar |
| Panos dos pés | bota de pano (até ~16 cm) com 6 tiras por pé cruzadas em oito no peito do pé | linho de mortalha | `cinza_mortalha` | vestir (pesos do corpo: Foot, ToeBase, Leg) | sobras de mortalha dos enterros |
| **Capuz pontudo** | fundo, com ponta ~14 cm acima do crânio inclinada para trás e aba 6–8 cm à frente do nariz | lã | `habito` | vestir | o rosto vira sombra e olhos: o "Escrivão dos Mortos" |
| Forro do capuz | interior preto em volta do rosto | lã | `tinta_preta` | vestir | moldura preta que faz os olhos acesos saltarem |
| **Mozeta esfarrapada** | capa curta em sino sobre os ombros, passando a ponta deles, com 12–16 pontas rasgadas | lã | `cinza_mortalha` | vestir (pesos de braço ≤30%) | era do Abade: ele a vestiu porque não sobrou quem presidisse o ofício |
| **Estola de ossos** | duas tiras de pano preto do pescoço ao joelho, com vértebras e falanges costuradas em fileiras | pano e osso | `tinta_preta` + `osso` | vestir (parte de cima do corpo, parte de baixo da saia; ossos copiam a estola) | relíquias dos irmãos, em arrumação de ossário (Évora, Sedlec) |
| Cinto de corda | corda torcida com nó e pontas na lateral esquerda | cânhamo | `cinza_mortalha` | vestir (pesos da saia; anel 100% Hips) | substitui o couro; segura livro, crânio e tinteiro |
| **Crânio pequeno** | crânio sem mandíbula (~12 × 8,5 × 11 cm) num arreio de cordão, pendurado por um cordão de ~15,5 cm que cai a ~12° da vertical, encostado na lateral do quadril direito, com a face meio de lado (para fora e ~45° para a frente) | osso | `osso` | prender (Hips) | crânio de um peregrino desconhecido que morreu à porta do mosteiro antes da peste: o único morto que ele nunca registrou no Livro dos Defuntos, levado junto ao corpo para não esquecer a página em branco |
| **Rosário de ossos** | duas voltas no punho esquerdo e um fio de ~30 cm pendendo | osso | `osso` | prender (LeftHand, modelado na pose) | a oração pelos mortos, feita dos próprios mortos |
| **Livro dos Defuntos** | códice grosso (20 × 28 × 9 cm, largura × altura × espessura) no quadril esquerdo, centro em ~(0,314, -0,037, 0,78), girado +72° em Z para a capa olhar para fora e um pouco para a frente e -8° em X, encostado na coxa a ~7 mm da saia; capa preta, cantoneiras e tiras de ferro | madeira, couro e pergaminho | capa `tinta_preta`, folhas `osso`, ferragens `ferro` | prender (Hips) | **objeto-chave**: o necrológio dos 41 nomes e a fonte do poder |
| Runa da capa | círculo com cruz e as letras V e C latinas entrelaçadas | — | `espectral` (emissivo) | prender (Hips) | sinal do *Liber Silentii*, feito de marcas de copista |
| Luz das folhas | 3 linhas de luz na borda das folhas | — | `espectral` (emissivo) | prender (Hips) | os nomes acordando |
| Fita marcadora | fita de seda de 2 cm × 19 cm (1,5 mm de espessura) pendendo da borda de baixo do livro | seda | `vermelho_rubrica` | prender (Hips) | **o único vermelho**: o copista que ainda ama os nomes |
| Corrente de biblioteca | 10 elos (~4 × 3,2 cm) em arco do cinto (~52° no anel) até a argola no topo da capa, junto à lombada, mais baixo em z≈0,89; toco de 2 elos pendendo da argola, o último partido | ferro | `ferro` | prender (Hips) | arrancada da estante |
| Tinteiro de chifre | chifre escuro na frente-direita do cinto (~-62° no anel, boca em ~(-0,195, -0,138, 0,962)), entre a estola e o crânio pequeno, com aro de ferro e tira de couro dobrada sobre a corda (visível de frente e no preview) | chifre | `tinta_preta` (aro `ferro`) | prender (Hips) | tinta de cinza das velas de finados |
| Luz do tinteiro | brilho na boca do chifre | — | `espectral` (emissivo) | prender (Hips) | o que faz o chamado funcionar |
| Pena | pena pálida espetada no tinteiro | pena | `osso` | prender (Hips) | a ferramenta que escreve e chama os nomes |
| **Cajado** | haste **reta** de freixo escurecido a fogo (~1,88 m, Ø 37 mm na pega, 41 mm no topo), mais alta que ele, com ponteira de ferro | madeira | `tinta_preta` (ponteira `ferro`) | prender (RightHand, modelado na pose) | carrega o abade para guiar o caminho |
| Amarras do crânio | tiras de couro no topo da haste subindo pelas têmporas do crânio, com arame | couro, ferro | `tinta_preta` | prender (RightHand) | o crânio vai amarrado, não espetado |
| **Crânio do Abade Ourique** | crânio adulto em tamanho real, com mandíbula presa por arame e boca entreaberta | osso | `osso` | prender (RightHand) | o juiz que ele carrega no alto e cujo nome nunca leu |
| Órbitas acesas | luz no fundo das órbitas | — | `espectral` (emissivo) | prender (RightHand) | rima com os olhos acesos dele |
| **Campainha de finados** | sino de mão (~9 cm de altura, Ø ~9,3 cm na boca) com badalo, pendurado por 2 elos de uma argola de arame à frente do queixo do crânio; boca em ~1,64 m na pose | ferro fosco | `ferro` | prender (RightHand) | tocada uma vez antes de chamar os mortos; é de ferro porque o bronze foi enterrado com a igreja |
| Mão/antebraço direitos | da mão até ~2 cm acima do cotovelo, menos as pontas dos dedos | pele morta | `necrose` | casca | o preço da necromancia |
| Pontas da direita | falanges distais | — | `tinta_preta` | casca | "como tinta seca" |
| Veias acesas | 3 linhas ramificadas no antebraço e 2–3 no dorso da mão | — | `espectral` (emissivo) | prender (RightForeArm / RightHand) | a luz dos mortos subindo pelo braço |
| Manchas da esquerda | falanges distais do polegar, do indicador e do médio | — | `tinta_preta` | casca | o ofício de copista, ainda vivo |
| **Almas (5)** | chamas pequenas sem figura humana, em forma de gota com línguas e um rastro torcido, de 7 a 14 cm | luz | `espectral` (emissivo) | prender (LeftHand, Hips ×2, Spine2, Head) | os irmãos que o acompanham; a da mão é o chamado em ação |

Total: **45 peças** no `design.json` (contando 5 almas).

**Setores.** Cada peça do `design.json` tem `"setor"`:
- `modelador`: corpo, olhos, barba, roupas (hábito, mangas, saia, meias, panos dos
  pés, capuz, forro, mozeta, estola e pontas), cinto de corda, ossos costurados na
  estola (seguem o pano), cascas das mãos e veias.
- `props`: tudo o que é rígido e preso a um osso: cajado (haste, ponteira, amarras),
  crânio do abade e órbitas, campainha, livro (capa, miolo, ferragens, runa, luz,
  fita), corrente, tinteiro, luz do tinteiro, pena, crânio pequeno com o cordão,
  rosário e as 5 almas.

## Paleta
Hierarquia:
- **1 dominante:** `habito`, quase preto frio.
- **2 secundárias:** `cinza_mortalha` e `osso`.
- **Sombra:** `tinta_preta`.
- **1 acento:** `vermelho_rubrica`.
- **1 cor de poder, emissiva:** `espectral`, com o núcleo claro em `olhos`.
- **Suporte:** `pele`, `necrose` e `ferro`.

Saíram o marrom-claro, o sépia, o pergaminho e o bronze.

| Chave | Hex | Uso | Significado |
|---|---|---|---|
| habito | #2A2B32 | hábito (tronco, saia em tiras, mangas), meias, capuz (**dominante**) | o preto beneditino que apodreceu em dois anos de covas |
| cinza_mortalha | #4E535A | mozeta, panos dos pés, cinto de corda, barba (**secundária**) | linho de mortalha, cinza de cripta |
| tinta_preta | #1F1E24 | forro do capuz, estola, capa do livro, cajado, amarras, chifre, pontas dos dedos, manchas de tinta | a tinta e a sombra; o ofício que virou rito |
| osso | #CBBE9C | crânio do abade, ossos da estola, rosário, crânio do cinto, folhas, pena (**secundária**) | marfim velho: relíquias limpas, devocionais |
| ferro | #8A8C90 | campainha, corrente, ferragens do livro, arame, ponteira, aro (metálico 1, rugosidade 0,65; o hex é o metal limpo, e a carepa e a ferrugem escuras vêm na textura) | ferro escuro e fosco: o bronze foi enterrado |
| pele | #8C8580 | rosto, pescoço, mão esquerda | o que ainda está vivo, mas já sem cor |
| necrose | #5B6C7E | mão e antebraço direitos | a mão que escreve está morrendo primeiro |
| olhos | #B4FFE8 | globos oculares (**emissivo**, 16) | a luz dos mortos já mora dentro dele |
| espectral | #3DFFC4 | órbitas do crânio, veias, runa, folhas, tinteiro, 5 almas (**cor de poder, emissiva**, 5,0) | a luz dos mortos: a única cor viva do personagem |
| vermelho_rubrica | #7A1C18 | **só** a fita do livro (**acento**) | a rubrica: o amor com que ele escrevia os nomes |

Os escuros vão do mais fundo para o mais claro: `tinta_preta` < `habito` < `ferro`
< `cinza_mortalha`. Assim a estola e o forro ficam mais pretos que o hábito, e a
mozeta se destaca sobre ele. O `ferro` se separa do pano pelo brilho metálico.
Os dois pretos ficam no piso de albedo do guia de materiais (`tinta_preta` ~31 sRGB,
`habito` ~43): mais fundo que isso a GI quebra e a lama e o lustro não aparecem. O
`ferro` segue o modelo físico do guia: o hex é o metal limpo (~140 sRGB, metálico
1), e o escuro vem da carepa de forja e da ferrugem não metálicas que cobrem a
maior parte da peça (ver `materiais_notas` no `design.json`). O
`osso` é o claro principal e leva o olho para o crânio, a estola e o rosário. O
`espectral` é saturado e emissivo e aparece em pontos espalhados do alto (olhos e
crânio) até o chão (almas). Isso cria um caminho de luz pelo corpo.

## Superfícies e desgaste
Para o Artista de materiais. Cada peça do `design.json` tem `superficie` e
`desgaste`. A cor continua a da paleta; muda só a textura. Quando a mesma cor
cobre outra superfície, a peça aponta para a variante `"<cor>__<superficie>"`
(lista completa em `design.json → superficies`). Nenhuma cor nova.

| Material | Onde | O que conta |
|---|---|---|
| **Lã grossa** (`habito`) | hábito, mangas, saia, meias, capuz | Lã velha de dois anos de covas. Fica lustrosa nos cotovelos e no peito, desbota no capuz e nos ombros, tem furos de traça e uma barra puída com lama seca. Ele ainda se veste de monge, mas o hábito apodrece com ele. |
| **Lã com lama** (`habito__barra`) | ~15 cm de baixo da saia, seguindo os dentes | A mesma lã, puída, com lama seca craquelada subindo da barra: os dois anos andando entre covas. Para a lama ler sem cor nova, a lã desce para 0,65–0,75 no detalhe e a lama fica no teto (1,0), com rugosidade 0,97. |
| **Lã gasta** (`habito__gasto`) | hábito e mangas a até ~8 cm dos cotovelos | A mesma lã, achatada e lustrosa (rugosidade ~0,72): o copista que passou a vida com os cotovelos na mesa. |
| **Lã feltrada** (`cinza_mortalha__la`) | mozeta | A capa do abade, mais fina e mais velha que o hábito, com pingos de cera de vela no peito: o ofício que ele preside sozinho. |
| **Linho de mortalha** (`cinza_mortalha`) | panos dos pés | Sobras dos enterros, encardidas de terra. |
| **Corda de cânhamo** (`cinza_mortalha__corda`) | cinto, cordão do crânio pequeno | Peluda e gasta, mais escura no nó: o cinto de couro foi trocado pelo que sobrou. |
| **Pano preto** (`tinta_preta`) | forro do capuz, estola | Fosco e fundo, sem brilho: a moldura que faz os olhos acenderem. Na estola, costuras grossas prendem cada osso. |
| **Couro preto** (`tinta_preta__couro`) | capa do livro, amarras do cajado, tira do tinteiro | Gasto até a madeira nos cantos do livro e polido onde a mão o abre: é o objeto mais manuseado dele. |
| **Freixo queimado** (`tinta_preta__madeira`) | haste do cajado | Madeira escurecida a fogo, rachada no veio e mais clara onde a mão direita aperta. |
| **Chifre** (`tinta_preta__chifre`) | tinteiro | Polido pelo uso, com escorridos de tinta seca na boca. |
| **Ferro** (`ferro`) | campainha, corrente, ferragens, ponteira, aro | Escuro, fosco e com ferrugem fina. Fisicamente: metal (metálico 1, hex claro) só nas arestas, rebites e pontos polidos; o resto é carepa de forja preta e ferrugem, não metálicas (detalhe 0,30–0,40, rugosidade 0,80–0,90), cobrindo ~50% na corrente e nas ferragens e ~65% na campainha. A **campainha** é ferro de enterro: crosta de terra das covas, polida só no lábio e no badalo, onde bate. O bronze foi para a terra com a igreja. A corrente tem a quebra áspera do elo arrancado da estante. |
| **Osso limpo** (`osso`) | crânio do abade, ossos da estola, rosário | Relíquias **limpas e devocionais**, sem terra nem carne, alisadas pelo toque. As contas do rosário brilham de tanto serem passadas. O crânio do abade é marfim velho, um pouco mais amarelo na calota. |
| **Osso velho** (`osso__velho`) | crânio pequeno do cinto | O único osso mais baço e com terra nas suturas: o peregrino sem nome, que nunca virou relíquia nem entrada no livro. |
| **Pergaminho** (`osso__pergaminho`) | folhas do livro | Amarelado, ondulado pela umidade, escuro nas bordas tocadas pelos dedos. |
| **Pena** (`osso__pena`) | pena | Barbas desgrenhadas e cálamo manchado de tinta. |
| **Pele cinzenta** (`pele`) | corpo | Seca e opaca, com poros e rugas finas e **nenhum rosado**. É o que ainda está vivo, mas já sem sangue. |
| **Pele morta** (`necrose`) | mão e antebraço direitos | Lisa, seca e fria, sem poros vivos, mais escura no punho e nos nós dos dedos. Sem ferida nem relevo de carne. |
| **Pele com tinta** (`tinta_preta__pele`) | pontas dos dedos das duas mãos | Na direita, preto que esfuma para a necrose, como tinta seca. Na esquerda, tinta entranhada nas unhas: o copista. |
| **Seda** (`vermelho_rubrica`) | fita do livro | Desbotada, desfiada só na ponta: a única coisa ainda bem cuidada. |
| **Luz** (`olhos`, `espectral`) | olhos, órbitas, veias, runa, folhas, tinteiro, almas | Sem textura e sem sujeira: a luz dos mortos é a única coisa limpa e nova nele. |

## Âncoras do roteiro → solução visual
| # | Âncora do roteiro | Solução | Motivo de referência usado |
|---|---|---|---|
| 1 | Cajado alto de freixo escurecido com o crânio do Abade Ourique amarrado no topo, órbitas acesas e campainha de ferro sob o queixo | haste reta `tinta_preta` presa a RightHand, quase vertical na pose; topo do crânio em ~2,01 m, por fora do contorno do capuz; amarras de couro pelas têmporas; órbitas `espectral`; campainha `ferro` fosco pendurada por elos sob a mandíbula; sem gancho | **cajado com crânio e órbitas acesas** (concept art, pixel art, Arc Games); é o motivo que lê "necromante" em silhueta |
| 2 | Ossos dos 41 irmãos como relíquia: estola com falanges e vértebras, rosário de ossos no pulso esquerdo, crânio pequeno no cinto de corda | estola `tinta_preta` com fileiras simétricas de vértebras e falanges `osso`; rosário em duas voltas no punho esquerdo com fio pendente; crânio pequeno de um **peregrino desconhecido** (não é de um irmão), pendurado por um cordão quase vertical (~12°) na lateral do quadril direito, com o osso mais baço e velho que o das relíquias | **ossos como ornamento** (Diablo: ombreiras e colares de ossos) arrumados como **ossário** (Capela dos Ossos de Évora, Sedlec): devocional, limpo, 12+ |
| 3 | Capuz fundo e pontudo, rosto na sombra, pele cinzenta e encovada, barba rala, olhos acesos em verde-azulado | capuz com ponta de ~14 cm para trás e aba 6–8 cm à frente do nariz; forro `tinta_preta`; `pele` cinzenta; alvos de rosto encovado; barba `cinza_mortalha`; globos oculares `olhos` emissivos | **capuz fundo com só os olhos brilhando** (o motivo mais repetido em concept art e pixel art) |
| 4 | Mão direita necrosada até o cotovelo: cinza-azulada, veias acesas, pontas pretas; manga rasgada; mão esquerda viva e manchada de tinta | casca `necrose` (antebraço, mão e falanges 1–2), casca `tinta_preta` nas falanges 3, veias `espectral` em tubos finos presos a RightForeArm/RightHand; manga direita rasgada acima do cotovelo; mão esquerda com a pele do corpo e as pontas manchadas | **partes do corpo "não humanas"**, com o poder consumindo o corpo (Wulirocks, Diablo); aqui só cor e luz, sem gore |
| 5 | Livro dos Defuntos maior e escuro, cantoneiras de ferro, corrente em arco, runa acesa, luz nas folhas, tinteiro aceso | códice 20 × 28 × 9 cm no quadril esquerdo, girado +72° em Z (capa para fora e um pouco para a frente), capa `tinta_preta`, ferragens `ferro`, folhas `osso`, runa latina (círculo, cruz, V e C) e linhas nas folhas em `espectral`, fita `vermelho_rubrica`, corrente de 10 elos com o toco partido pendendo do livro; tinteiro de chifre `tinta_preta` com luz `espectral` na frente-direita do cinto, visível de frente | **grimório escuro, acorrentado, com runas acesas** (Necromantic Grimoire do Skyrim, concept art) |
| 6 | Hábito quase preto em farrapos na barra e nas mangas, mozeta esfarrapada, cinto de corda, pés em panos | hábito `habito` com 14–18 tiras e rasgos laterais na barra; mangas em farrapos; mozeta `cinza_mortalha` com 12–16 pontas; corda `cinza_mortalha`; bota de pano com tiras em oito nos pés | **robe preto em farrapos** (packs de referência, robes de necromante do Skyrim) e **ombros alargados** (ombreiras em concept art), aqui feitos com pano, não com armadura |
| 7 | Pose de poder: costas curvadas, cabeça quase neutra com o olhar vindo por baixo da aba do capuz pontudo e os olhos acesos, mão esquerda estendida com a palma para baixo, mão direita no cajado | Spine+Spine1+Spine2 = 22°, Neck 18 e Head -34: o pescoço vai à frente e o rosto olha por baixo da aba, com os olhos acesos visíveis; LeftArm [32,0,18] leva o braço para o lado e para a frente, fora do contorno, com punho caído, palma para baixo e dedos em garra; alma subindo sob a palma, acima do livro; RightArm [-10,50,75], RightForeArm [100,0,0] e RightHand [0,28,0] deixam a haste vertical, com os dedos fechados em volta dela (pega de força: 35–40/45–50/30); passo curto com o pé esquerdo à frente | **gesto de invocação** com magia saindo da mão (wallpapers e fan art de "soul fire") |
| 8 | Uma só cor de poder (olhos, órbitas, runa, folhas, tinteiro, veias, 3–5 almas); vermelho-rubrica como único quente | `espectral` #3DFFC4 (emissão 5) em todos esses pontos, `olhos` como o núcleo claro dela; **5 almas** em forma de chama, sem figura humana; `vermelho_rubrica` só na fita | **uma única cor espectral saturada sobre roupa quase preta** (wallpapers de "green soul fire", Minecraft Dungeons, JayGraphixx) |

O espírito Tomé não entra no modelo, só no prompt de cena. Não há sangue, carne,
ferida nem crânio "expressivo". A runa usa só cruz e letras latinas, nada de
hebraico, árabe, runas nórdicas ou pentagramas (conforme a nota do Roteirista).

## Notas para o Modelador
**Convenções:** frente = -Y, esquerda dele = +X, pés em z = 0. O corpo tem 1,72 m em
T-pose (`criar_humano(..., altura_m=1.72)` e depois `tpose(arm)`). As coordenadas
do `design.json` são aproximadas e valem para a **pose de apresentação** quando a
peça é "modelada na pose"; nas outras, valem para a T-pose.

**Ordem sugerida:**
1. Corpo.
2. Todas as `zona(...)`: braço direito até o cotovelo, antebraço e mão direitos,
   pontas dos dedos, pernas, pés, tronco e barba.
3. Cascas de dentro para fora: meias, habito_tronco, necrose, pontas, manchas e
   barba.
4. `ocultar_pele`.
5. Peças `vestir`: panos dos pés (bota de pano + tiras, pesos do corpo), saia,
   mangas, capuz, forro, mozeta, estola, estola_pontas e ossos da estola.
6. `posar(arm, pose_apresentacao)`, para modelar no mundo as peças que dependem da
   pose: cajado com crânio e campainha, rosário e almas.
7. Levar essas peças ao descanso pela inversa do osso e `prender`.

**Mão necrosada (como fazer):** use uma **casca de material próprio**, não pintura no
corpo, porque cada cor precisa ser um material com o nome da chave.
- `mao_direita_necrose`: `zona(corpo, [RightForeArm, RightHand, falanges 1–2])`,
  estendida ~2 cm acima do cotovelo. Faça `casca(..., m['necrose'], afastamento=0.001,
  ocultar=True)`.
- `mao_direita_pontas`: a mesma técnica, nas falanges 3, em `tinta_preta`.
- Veias: **tubos finos** (raio de 1,2 a 1,5 mm), presos a RightForeArm e RightHand.
  Projete os pontos na superfície da casca e afaste-os 1 mm pela normal. Ficam no
  dorso e no lado de fora, onde aparecem de frente.
- O `habito_tronco` do lado direito para no cotovelo. A `manga_direita` é curta e
  rasgada.

**Olhos acesos:** os globos oculares usam `m['olhos']`, com emissão 16. Eles **precisam
aparecer no preview**. Se a aba do capuz os esconder, recue a aba 1–2 cm. Não
diminua a emissão.

**Divisão com Props:** as peças com `"setor": "props"` (cajado, crânios, campainha,
livro, corrente, tinteiro, pena, rosário e almas) agora são do Artista de props, em
`props.py`. O Modelador mantém o corpo, as roupas, o cinto, os ossos da estola, as
cascas das mãos e as veias. Os passos 6 e 7 abaixo valem para quem modelar os props.

**Animação (o essencial do padrão):**
1. **As pernas precisam andar.** A saia começa no quadril, tem pesos suavizados e
   rasgos laterais. As tiras da barra ficam acima de z = 0,03. A estola de baixo e
   os ossos dela copiam os pesos da saia. As pontas da corda e o crânio pequeno
   ficam nas laterais, fora do caminho das coxas.
2. **Os braços precisam descer e se estender.** Limite a influência de
   LeftArm/RightArm na mozeta a ≤30%. Não ponha nada rígido atravessando o braço.
3. **O capuz precisa deixar a cabeça girar** ±30°. A ponta fica 100% em Head.
4. **Acessórios rígidos:**
   - em Hips: livro, corrente, fita, runa, crânio pequeno, tinteiro, pena e duas
     almas (o cinto de corda é `vestir` com os pesos da saia: o anel sai 100% Hips
     e as pontas seguem a coxa);
   - em RightHand: cajado, crânio do abade, órbitas, amarras e campainha;
   - em LeftHand: rosário e alma_chamada;
   - em Spine2: alma_ombro;
   - em Head: alma_cranio;
   - em RightForeArm: veias.
5. **Pose:** veja `pose_notas` (Head -34, LeftArm [32,0,18], RightArm [-10,50,75],
   RightForeArm [100,0,0], RightHand [0,28,0]). Se a saia rasgar com o passo, zere
   as pernas.
6. **Pega do cajado:** haste de Ø 37 mm assentada na palma: ~5 mm mais longe da palma
   que no #12 e ancorada no osso RightHand, não no dedo médio. Dedos da direita em Z,
   falanges 1/2/3: indicador 30/40/30, médio 32/45/32, anelar 34/44/25 e mínimo
   20/25/30. Polegar `RightHandThumb1 [-20,0,0]`: ele envolve a haste pela frente, por
   cima do indicador. Tolerância: nenhum vértice mais de 1 mm dentro da madeira e vão
   ≤ 3 mm nas polpas e na palma. Ajuste livre de ±5° por falange (±10° no polegar),
   registrado no `modelo.md`. Se nem assim fechar, afine só a pega para Ø 34 mm. A
   ordem está em `pose_notas`.

**Posições finais dos props (render #11, medidas no `props.md`):** os presos em Hips
valem igual na T-pose e na pose (Hips não gira); os da mão valem na pose.

| Peça | Posição (m) | Observação |
|---|---|---|
| Livro (centro) | (0,314, -0,037, 0,78), +72° Z, -8° X | ~7 mm da saia |
| Corrente | cinto (0,148, -0,151, 0,986) → argola do livro (0,309, -0,104, 0,941) | mais baixo em z = 0,888 |
| Tinteiro (boca) | (-0,195, -0,138, 0,962), ~-62° no anel | tira dobra no cinto em (-0,161, -0,120, 1,012) |
| Crânio do peregrino | centro (-0,293, -0,055, 0,82); nó (-0,210, -0,050, 0,994) | cordão 15,5 cm a 12°; face 45° para a frente |
| Cajado (pega) | (-0,458, -0,225, 1,156) na pose, recuada ~5 mm da palma (item 6) | eixo a 1,3° da vertical; topo do crânio em 2,015 |
| Campainha | argola (-0,467, -0,311, 1,79); boca em z ≈ 1,64 | 1,2 cm da haste |
| Alma do chamado | (0,602, -0,535, 1,066) na pose | 27 cm sob a palma, 3,4 cm do fio do rosário |

**Emissão:**
- `espectral` = 5,0 e `olhos` = 16. Nenhuma outra cor emite.
- Se o render estourar, baixe o `espectral` para 3,0–4,0, sem zerar. Os olhos
  ficam em 16: com menos, somem na sombra do capuz.
- Com a roupa quase preta, use um fundo de render claro (o padrão do estúdio) para o
  contorno ler bem. A luz que vem do personagem é a cor espectral.

**Essencial (não simplificar):**
1. **Capuz pontudo** com o forro preto e os **olhos acesos visíveis de frente**.
2. **Cajado reto com o crânio no topo**, órbitas acesas e campainha de ferro, por
   fora do contorno do capuz (`silhueta.png`).
3. **Mozeta esfarrapada** alargando os ombros e **barra em tiras**.
4. **Braço esquerdo estendido** com a palma para baixo e a **alma subindo** sob ela.
5. **Estola com ossos**, **rosário** e **crânio pequeno** no cinto.
6. **Antebraço direito necrosado** à mostra, com as veias acesas.
7. **Livro** grande e escuro, com a runa acesa, a **fita vermelha** visível de frente
   e a corrente.
8. **As 10 cores usadas.** Atenção às pequenas: `vermelho_rubrica` (fita), `olhos`,
   `necrose` e `cinza_mortalha`. Se a barba sair, a mozeta, a corda e os pés ainda
   usam `cinza_mortalha`.

**Pode simplificar:**
- a barba, a pena, a ponteira, `alma_cranio` e `alma_baixa` (mínimo de 3 almas);
- `estola_ossos_pontas`;
- os rasgos verticais da saia (bastam as tiras);
- as tiras dos pés (basta a bota de pano);
- o arame do crânio.

**Não incluir:**
- o espírito Tomé, servos esqueletos, almas com rosto ou corpo humano;
- sangue, carne exposta ou ferida;
- gancho de pastor, bronze, couro marrom claro;
- letras legíveis ou símbolos de outras escritas.

## Histórico de correções
- **2026-12-21 — Dúvidas do Artista de materiais após o render #16.**
  - **Variantes registradas** em `superficies` e nas peças: `habito__barra` (saia,
    `subpartes.barra`), `habito__gasto` (cotovelos do tronco e das duas mangas,
    `subpartes`) e `osso__velho` (cor do `cranio_cinto`). Mesmo hex, nenhuma cor nova.
  - **Ferro:** de metálico 0,6 com #3A3D42 para **metálico 1, #8A8C90 (~140 sRGB),
    rugosidade 0,65**. O escuro passa para a textura: carepa de forja e ferrugem não
    metálicas (detalhe 0,30–0,40, rugosidade 0,80–0,90) em ~50–65% da peça, com o metal
    exposto nas arestas, no lábio e no badalo. O sino e as ferragens têm que continuar
    escuros no preview.
  - **Pretos no piso do guia:** `habito` #1C1D22 → **#2A2B32** (~43 sRGB) e
    `tinta_preta` #0D0C10 → **#1F1E24** (~31 sRGB). Com albedo tão baixo, o especular de
    4% domina o pixel, então o render clareia pouco e a leitura de "quase preto"
    continua. O forro fica ~1,9× mais escuro que o hábito, e a ordem dos escuros não
    muda. A silhueta é preta chapada (não muda), e o `espectral` emissivo continua
    sendo a única luz forte sobre o pano.
- **2026-12-21 — Pega do cajado após o render #12.** A haste continua com Ø 37/41 mm,
  assenta na palma (recua ~5 mm, de −4,2 mm para 0 a +1 mm) e passa a ser ancorada em
  RightHand, então os dedos não movem mais o cajado. Dedos em Z: indicador 30/40/30,
  médio 32/45/32, anelar 34/44/25 e mínimo 20/25/30. O polegar entra no design:
  `RightHandThumb1 [-20,0,0]`, por cima do indicador. Tolerância: no máximo 1 mm
  dentro da madeira e vão de até 3 mm. Se não fechar, a pega afina para Ø 34 mm.
- **2026-12-21 — Design alinhado ao modelo entregue (Modelador rodada 3, Props
  render #11).** As coordenadas antigas caíam dentro do corpo ou da saia; valem as
  medidas do `props.md`.
  - **Aceitos:** livro em (0,314, -0,037, 0,78), +72° Z e -8° X. Corrente de 10 elos
    do cinto à argola no topo da capa, com toco partido. Tinteiro com a boca em
    (-0,195, -0,138, 0,962) a -62° no anel. Fita de 20 × 1,5 mm (seda real, ainda lê
    de frente). Alma do chamado 27 cm sob a palma (folga do rosário). Almas ombro,
    crânio, chão e baixa nas alturas entregues.
  - **Crânio do peregrino:** aceito o centro (-0,293, -0,055, 0,82), com a face a 45°
    e o cordão de 15,5 cm a 12° da vertical, num arreio sem furo. Com 8 cm, o crânio
    entraria na saia; os 12° são o cordão apoiado no quadril, e o spring bone assenta
    o resto.
  - **Campainha:** aceita a boca em ~1,64 m, com a argola à frente do queixo. Subir
    6 cm colaria o sino no queixo ou pediria um sino menor que a referência; a
    leitura na silhueta não muda.
  - **`pes_panos`:** técnica `casca` → `vestir` (bota de pano + 12 tiras em oito).
  - **Pega do cajado:** os dedos da direita saem de 55/65/40 para 35/45/30
    (indicador) … 40/50/30 (mínimo), em cascata de pega de força, para fechar em volta
    da haste de Ø 37 mm sem entrar na madeira. Tolerância de ±5° para o Modelador no
    close. Cajado com Ø 37/41 mm e a pega em (-0,458, -0,225, 1,156) na pose.
- **2026-12-21 — Texto da âncora 7 alinhado ao roteiro.** A tabela de âncoras e
  o item de pose do histórico passam a dizer: cabeça quase neutra, olhar por baixo
  da aba do capuz pontudo, olhos acesos. Valores de pose e `design.json` inalterados.
- **2026-12-21 — Revisão rodada 3 e novos setores (Props e Materiais).**
  - **Pose ratificada:** o Designer assume os ajustes do Modelador. Ficam Head -34
    (com -16/-20 o preview só via as pálpebras), LeftArm [32,0,18] (o braço que
    chama sai do contorno de frente e a alma fica acima do livro), RightArm
    [-10,50,75], RightForeArm [100,0,0] e RightHand [0,28,0] (haste vertical com a
    mão fechada nela). `pose_notas` foi reescrito só com esses valores e a âncora 7
    foi atualizada. A pose antiga, registrada no item mais abaixo, não vale mais.
  - **Olhos:** emissão de 6 para 16 (o olho é o ponto mais aceso do rosto sem
    estourar).
  - **Livro:** 20 × 28 × 9 cm, girado +72° em Z (o sinal +Z põe a capa para fora e
    um pouco para a frente pela convenção +X = esquerda), encostado na coxa
    esquerda.
  - **Tinteiro:** saiu de trás do quadril para a frente-direita do cinto (~-50° no
    anel), entre a estola e o crânio pequeno, para aparecer de frente e no preview.
    O crânio pequeno passa a pender na vertical, encostado na lateral do quadril.
  - **Cinto de corda:** técnica alinhada com o modelo (`vestir` com os pesos da
    saia).
  - **Crânio pequeno:** passa a ser de um peregrino desconhecido que morreu à porta
    do mosteiro antes da peste, o único morto que ele nunca registrou no Livro dos
    Defuntos (roteiro corrigido). Osso mais baço e velho que o das relíquias.
  - **Setores e superfícies:** cada peça ganhou `setor` (`modelador` ou `props`),
    `superficie` e `desgaste`, e as cores com mais de uma superfície usam variantes
    `"<cor>__<superficie>"` (bloco `superficies` no `design.json`). Nova seção
    "Superfícies e desgaste". Nenhuma cor nova.
- **2026-12-21 — "Não tá parecendo um necromante" (pedido do usuário).** O preview
  lia como frade ou pastor: hábito cinza-marrom liso, cinto de couro marrom, gancho
  com sino dourado, pés descalços, rosto iluminado e nenhum símbolo de morte. Com as
  referências de gênero (`referencias.md`) e as âncoras reescritas no roteiro, o
  design foi refeito:
  - **Silhueta:** de "ponto de interrogação apoiado num gancho" para triângulo alto
    com capuz pontudo, mozeta esfarrapada, barra em tiras e cajado reto com crânio
    no topo. O capelo e o escapulário liso saíram; entraram mozeta e estola de
    ossos.
  - **Paleta:** saíram `carvao`, `sepia`, `pergaminho`, `bronze` e `azul_finados`.
    Entraram `habito` (#1C1D22), `cinza_mortalha`, `osso`, `necrose` e `espectral`
    (#3DFFC4, emissão 5). `pele` passou a cinzenta (#8C8580) e `olhos` passou a
    emissivo (#B4FFE8). O ferro ficou mais escuro e fosco, o vermelho ficou mais
    escuro e continua só na fita.
  - **Cajado:** passou para a mão **direita**. É reto, com o crânio do Abade Ourique
    (órbitas acesas) e a campainha de **ferro**. Não tem gancho.
  - **Mãos:** a direita está necrosada até o cotovelo (casca `necrose`, pontas pretas,
    veias emissivas) e a manga direita está rasgada. A esquerda é viva e chama os
    mortos.
  - **Livro:** foi para o quadril **esquerdo**, ficou maior e escuro, com
    ferragens de ferro e runa emissiva.
  - **Novas peças:** estola de ossos, rosário, crânio pequeno anônimo, cinto de corda,
    panos nos pés, barba rala e 5 almas. São 45 peças.
  - **Rosto:** alvos mais encovados (bochechas, têmporas, cabeça sem gordura, cenho e
    boca caídos). `weight` baixou de 0,3 para 0,25.
  - **Pose:** chamado dos mortos, com o braço esquerdo estendido [60,0,-22], a mão
    direita no cajado, o olhar por baixo da aba do capuz com os olhos acesos e um
    passo curto. Segue a convenção de
    `_normalizar_rolls`.
- **2026-12-21 — Novo padrão: humano realista e riggado (pedido do usuário).**
  - Estilo "3D realista, riggado (Mixamo)", com `rig: "mixamo"` e o bloco `humano`.
  - `altura_m` de 1,72 m, medida no corpo ereto em T-pose.
  - A curvatura saiu da malha e foi para `pose_apresentacao`.
  - Peças com `tecnica` (`casca`, `vestir` ou `prender`).
  - `olhos` passou a ser cor exigida.
  - Limite de 100 000 triângulos.
