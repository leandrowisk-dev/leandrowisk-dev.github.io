# Venâncio Cardo — Design

**Versão v3 (22/12/2026): v2 + armadura de osso, ferro negro e couro.** As medidas
completas estão em `armadura-v3.md`; o resumo, em [Armadura v3](#armadura-v3). Onde este
texto descrever a v2 de outro jeito (props presos na corda, voltas da corrente, 10 cores,
41 ossos), vale a v3.

**Base v2.** A proposta `design-v2.md` foi aprovada inteira pelo usuário em
21/12/2026 e está aplicada aqui e no `design.json`. O que mudou em relação à v1, e o
que cada setor precisa adaptar no código, está em
[Mudanças v2 → para cada setor](#mudanças-v2--para-cada-setor).

## Conceito visual
**"Um monge que carrega a espinha dos irmãos, e a única luz dele é a dos mortos."**
Venâncio ainda se veste de beneditino: túnica carvão, escapulário preto e, por cima,
o capuz com mozeta cinza do Abade Ourique, que ele vestiu porque não sobrou quem
presidisse o ofício. Os ossos dos irmãos que ele ainda não libertou não estão
espalhados pela roupa. Estão num desenho só, uma coluna de vértebras costurada nas
costas do escapulário, como relíquia de ossário. No alto do cajado vai o crânio do
abade, o único juiz que ele teme. Toda a magia aparece numa cor só, um verde-azulado
espectral, nos olhos, nas órbitas do crânio, no livro, no tinteiro, nas veias da mão
que escreve e nas três almas. O vermelho da rubrica é o único calor que sobrou do
copista.

O que tirou o ar de "plástico" na v2 (técnicas da referência aprovada, sem copiar
peça nenhuma):
- **blocos de valor grandes**, numa escala de 4 valores;
- **pano com peso**, simulado onde é solto e justo onde é justo;
- **corte real** e poucos rasgos, no lugar do dente de serra;
- **um motivo forte nas costas**, no eixo do corpo;
- **menos enfeite espalhado**;
- **props presos à roupa**, em cachos que mostram o peso.

O corpo é **anatômico e ereto em T-pose** (padrão do estúdio: humano realista,
esqueleto Mixamo). A curvatura e o gesto de chamar ficam na `pose_apresentacao`,
que não muda na v2.

## Silhueta
- **Forma base: ampulheta alta e estreita.** No topo fica um **bloco cinza**, o capuz
  baixo com a mozeta (~0,58 m de largura, ~1/4 da altura). A corda marca a cintura
  (~0,34 m) e a saia em godê abre até ~0,72 m na barra. A proporção capuz : mozeta :
  saia é ≈ 1 : 1,2 : 3,5. Em T-pose são ~30 cm de capuz, 28 cm de mozeta nas laterais
  (36 cm atrás) e ~100 cm de saia, do cinto à barra. O corpo é magro e justo e o
  volume vem só do pano, sem ficar "gordo". Na pose, o tronco se curva ~22° para a
  frente.
- **O capuz sem chifre.** O roteiro pede "capuz pontudo" e o diretor proíbe ponta no
  alto da cabeça. A solução tem três partes:
  - de frente, um **arco ogival suave**, com o ápice arredondado só ~5 cm acima do
    crânio;
  - a "ponta" virou uma **cauda de capuz** (*liripipe*, séc. XIV) de 32 cm, que cai
    pelas costas;
  - de perfil, o capuz é uma **gota deitada**: a ponta existe, mas tem caimento.
- **Elemento marcante:** o cajado reto com o crânio no topo, à direita dele (-X), e do
  outro lado o braço esquerdo estendido, com a **manga pendente** caindo em cortina e a
  alma subindo sob a palma. De costas, a linha **cauda do capuz → coluna de vértebras
  → sacro**, clara sobre o escapulário preto.
- **Assimetria:** as roupas grandes são simétricas (gosto do diretor). A assimetria
  fica nos braços e nos props:
  - braço esquerdo (o que chama): manga pendente e rosário em 3 voltas;
  - braço direito (o do cajado): manga cortada 4 cm acima do cotovelo, faixa de linho
    e antebraço necrosado nu;
  - livro grande pendurado da corrente no quadril esquerdo, e um cacho menor (tinteiro
    no nó e crânio do peregrino na ponta da corda) na frente-direita.

  De longe, a figura é **uma cortina de um lado e uma linha do outro**.
- **Teste de silhueta (preto chapado, de frente):**
  1. ogiva baixa do capuz, sem ponta no alto;
  2. ombros redondos da mozeta, mais largos que a cintura;
  3. cortina da manga esquerda;
  4. linha do cajado terminando no crânio redondo, com o sino;
  5. barra larga do godê, com poucos cortes.

  De perfil aparece a gota deitada com a cauda. São três motivos de "necromante"
  (capuz, cajado com crânio, pano em farrapos com corte), mais o gesto.
- **Proporções:** anatomia real, ~7,5 cabeças (cabeça ~0,23 m), ombros e quadril
  estreitos no corpo.

### Frente (pose de apresentação; à esquerda da imagem fica o lado direito dele)
```
        (O)           crânio do abade, órbitas acesas (topo ~2,01 m)
         Y  ¤         campainha de ferro
         |     .-^-.          capuz em ogiva suave, SEM bico no topo
         |    / ___ \
         |   | |o o| |        abertura preta (forro) com 2 olhos verdes
         |  _/ \___/ \_
         | /   MOZETA   \____________________
         ||    (cinza)   |==================\    braço esq. estendido
         | \__   ##   __/\    manga         )@   mão + rosário (punho claro)
         |   |   ##   |   \   pendente     /       ~ alma subindo
         |   |   ##   |    \___  _   ___ /
         |  =ò===##===@=      ' '  ''              corda; nó à frente-direita
         |  U|   ##   |[#]                         tinteiro + crânio num cacho | livro
         |   |   ##   |[#]
         |  /    ##    \ |                         fita vermelha (único quente)
         | /     ''     \                          franja de 5 falanges
         |/    TÚNICA    \
         /     (godê)     \
        /___/\_________/\__\                       barra limpa, 3–5 cortes reais
```

### Perfil (lado esquerdo dele, voltado para a câmera)
```
                    __
                 .-'  `-.__          gota deitada: a ponta cai para trás...
                /  ___     `-._
               | /o  |  CAPUZ   `--.__   ...e vira a cauda pelas costas
               |(  >/              |  \
                \_ /   MOZETA      /   |
        ======== \_______________/    |     braço estendido + manga pendente
          \ manga/   |##|          \   |
           \____/    |##| (pende)   \  |    costas curvas a 22°; a cauda
                     |##|            | o    termina sobre a 1ª vértebra
             [#]====ò|##|============|=o    corda
             [#]     |##|            | O    coluna de vértebras
              |      |##|            | O
             /       |__| franja      \▼    sacro
            /                          \
           /          TÚNICA            \
          /_______/\_________/\__________\  barra ~2 cm mais longa atrás
```

### Costas
```
              .-^-.            ogiva arredondada, sem ponta
             /     \
            |   |   |          cauda do capuz desce no eixo
          __/   |   \__
         /   MOZETA    \
    ====|    (cinza) V  |====  ponta da cauda (~1,30 m, T-pose)
         \___  .o.  ___/
            |  |o|  |          ESCAPULÁRIO PRETO, painel livre
            |  |o|  |          coluna: 14 vértebras, crescendo para baixo
       =====|  |O|  |=====     a corda passa POR BAIXO do painel
            |  |O|  |
            |  \▼/  |          sacro (fim da coluna)
           /|   |   |\
          / |   |   | \        painel liso até ~22 cm do chão
         /  |___|___|  \
        /___/\______/\__\      barra com 2 cortes atrás
```
O ponto focal das costas é a linha cauda → coluna → sacro, clara sobre preto, no eixo
do corpo. Ela responde à pergunta "o que é isso de costas?" com "um monge que carrega
a espinha dos irmãos". O contorno de costas é o mesmo da frente; o desenho vem dos
valores.

### Altura (`altura_m` = 1,72)
Venâncio mede 1,72 m ereto, em T-pose, do calcanhar ao topo do crânio (a altura do
objeto `corpo`). Capuz, cajado e almas não entram na conta. Em T-pose, o ápice do
capuz fica em ~1,77 m e a ponta da cauda em ~1,30 m. Na pose de apresentação, o topo
do crânio fica em ~1,60 m, o ápice do capuz em ~1,65 m e o topo do crânio do abade em
~2,01 m.

## Rosto e corpo
O rosto não ganha rodada extra: só precisa não parecer manequim (gosto do diretor,
`tecnicas-referencia.md` §8). Nada muda aqui na v2.
- **Corpo (macros):** masculino (`gender` 1,0), ~50 anos (`age` 0,69), magro e gasto
  (`muscle` 0,3, `weight` 0,25), ibérico (`race` caucasian 0,9).
- **Pele cinzenta** (`pele` #8C8580): apagada, sem rosado. Aparece no rosto, no pescoço
  e na mão esquerda.
- **Rosto encovado (alvos):** bochechas e têmporas fundas, maçãs salientes, olheiras,
  cenho duro, cantos da boca caídos, nariz longo com o dorso marcado, **barba grisalha
  rala** (`cinza_mortalha__pelo`).
- **Olhos acesos** (`olhos` #B4FFE8, emissão 16): os dois pontos de luz dentro da boca
  preta do capuz.
- **Mão e antebraço direitos necrosados** (`necrose` #5B6C7E), da borda da manga (4 cm
  acima do cotovelo, sob a faixa de linho) até os dedos, com **veias acesas** e
  **pontas pretas**. Sem ferida, sem carne, sem deformação.
- **Mão esquerda viva**, com as pontas do polegar, do indicador e do médio manchadas
  de tinta.
- **Cabelo:** a tonsura fica escondida pelo capuz e não é modelada.

## Armadura v3
Não é armadura de guerra, é relicário vestido: osso, ferro e couro, os materiais do cajado
e do livro, agora no corpo. O usuário aprovou estas peças. Nenhuma vem do Templário.

| Peça (`design.json`) | Forma | Cor | Osso |
|---|---|---|---|
| `ombreira_esquerda`, `ombreira_direita` | 3 placas de osso em telha por ombro. A de cima é uma **omoplata**, com crista e acrômio na quina do ombro. Moldura e 15 rebites de ferro. Borda de baixo em osso quebrado. Espelhadas | `osso__placa`, `ferro__negro` | Shoulder (placa 1), `sec_ombro_*1` e `*2` (placas 2 e 3) |
| `ombreira_correias` | arreio de couro (22 mm) sobre a mozeta e sob o capuz, com colchete de capa de ferro no peito | `couro`, `ferro__negro` | pesos da mozeta, sem Arm |
| `cinto_couro` | faixa de 50 mm em z = 0,958, logo abaixo da corda; fivela em ogiva deitada; ponta justa | `couro`, `ferro__negro` | Hips |
| `cinto_argolas` | 4 argolas em D: tinteiro, crânio do peregrino e 2 para a corrente do livro | `ferro__negro`, `couro` | Hips |
| `bracadeira` | antebraço **direito**, 100 mm, aberta no dorso; 3 tiras de ferro em grade sobre a veia acesa | `couro`, `ferro__negro` | RightForeArm |

- **Silhueta:** a quina do acrômio e os dois degraus são o segundo ponto de leitura, depois do
  cajado. Sem espinhos. No máximo 0,60 m entre as ombreiras, com os braços baixos.
- **Assimetria:** ombreiras e cinto são simétricos. A braçadeira existe só à direita e reforça a
  diferença entre os braços. A história é "ferro para segurar a necrose que sobe".
- **Props da cintura:** todos pendem das argolas do cinto. A corrente do livro faz um V raso entre
  duas argolas e sai da corda.
- **Pano:** a mozeta assenta sob as placas e afunda sob as correias. O cinto franze a túnica, a
  saia e o escapulário da frente. O das costas passa por cima do cinto, então a coluna de
  vértebras fica inteira.
- **Paleta:** entra só `couro` (#4A352A), porque o couro preto sumiria sobre o escapulário. São 11
  cores.

## Roupas e acessórios
### Camadas de roupa, de dentro para fora
Técnicas do `metodo-estudio.md` §2 e números do `tecnicas-referencia.md` §1–3. Medidas
em T-pose, com o corpo de 1,72 m.
- **Justa:** casca da pele, empurrada pela normal.
- **Rígida:** volume, remesh, alisar e reduzir.
- **Solta simulada:** Cloth com pinning, colisão e assentamento por gravidade.

| # | Peça (`design.json`) | Material | Valor (cor) | Técnica | Forma e medidas |
|---|---|---|---|---|---|
| 1 | `meias` | lã | carvão (`habito`) | **justa**, casca de 3,5 mm | perna inteira |
| 2 | `pes_panos` | linho de mortalha | cinza (`cinza_mortalha`) | justa (bota de pano) + tiras | bota até ~16 cm com 6 tiras em oito por pé (não muda) |
| 3 | `habito_tronco` | lã grossa em sarja | carvão | **justa**, casca de **4,5 mm** (era 15) | tronco do quadril (z≈0,90) ao pescoço; braço esquerdo até o punho (manga justa de baixo) |
| 3 | `manga_direita` | lã | carvão | **justa**, casca de 4,5 mm | da cava até 4 cm acima do cotovelo, borda crua (±6 mm), sem farrapos |
| 3 | `habito_saia` | lã | carvão | **solta simulada**, presa em 2–3 fileiras sob a corda | **godê**: perímetro da barra ~2× o da cintura, ~0,72 m de frente; barra a 5 cm do chão na frente e 3 cm atrás; **barra limpa** com 3–5 **cortes reais** de 10–28 cm, só nas laterais e atrás |
| 4 | `manga_esquerda` | lã | carvão | **solta simulada**, presa no meio do braço | **manga pendente**: boca de raio ~13 cm terminando ~3 cm antes do punho; cortina ~28 cm sob o antebraço, ponta de baixo alongada; 2 rasgos de ~15 cm |
| 5 | `faixa_braco` | linho | cinza (`cinza_mortalha`) | **justa**, casca de ~8 mm | 4 cm de largura, 2 voltas, de 6 a 2 cm acima do cotovelo direito, nó com 2 pontas de 5 cm do lado de fora |
| 6 | `escapulario_frente` | lã batida, fosca | **preto** (`tinta_preta`) | **solta simulada**, presa nos ombros | 28 cm de largura; a corda passa **por cima**; termina em z≈0,45 com a **franja de 5 falanges** |
| 6 | `escapulario_costas` | lã batida | preto | **solta simulada**, presa nos ombros | 28 cm; a corda passa **por baixo**; cai livre até z≈0,22 e leva a **coluna de vértebras** |
| 7 | `cinto_corda` | cânhamo | cinza (`cinza_mortalha__corda`) | justa (anel) + pontas com os pesos da saia | z≈1,00, logo acima do `cinto_couro`; **nó à frente-direita (~-40°)**, pontas livres até ~0,62 e ~0,80 m, por cima do couro |
| 8 | `capuz` | lã feltrada | **cinza** (`cinza_mortalha__la`) | **justa** pela receita do capuz; **cauda solta simulada** | ápice ~5 cm acima do crânio; volume de 2,6–3,8 cm; abertura em superelipse avançando ~4 cm, aba enrolada de 1,2 cm; **cauda de 32 cm** (9 → 3 cm) até ~1,30 m nas costas |
| 8 | `mozeta` | lã feltrada | cinza | **solta simulada**, presa no decote | ~0,58 m de ombro a ombro; frente em ponta redonda até ~1,30; laterais até o meio do braço; costas até ~1,22; barra limpa com 3 cortes na frente e nas laterais e 2 atrás (6–14 cm) |
| 9 | `capuz_forro` | lã preta | preto | lado de dentro do capuz (Solidify 4 mm) | aparece só na abertura: a **boca preta** |

**Regras de camada** (`design.json → pano`):
- a folga entre camadas é de 1,4–2,4 cm, e a de cima colide com a de baixo;
- a folga da saia sobre as pernas é de 2–4 cm;
- a perna **nunca** atravessa a saia nem o escapulário (tolerância zero, medida);
- a lã dobra largo (rigidez de dobra alta) e o embolo fica abaixo de 8%;
- o pano solto tem 3–5 mm de espessura, com parede na barra e **avesso** (`<cor>__avesso`, detalhe ~0,4);
- rasgo é corte real com borda irregular, nunca vinco nem dente de serra.

**Ossos que seguem o pano** (Modelador, com malhas-base do Props; todos **rígidos**, cada
um com os pesos do ponto onde assenta):
- `escapulario_coluna`: 14 vértebras vistas por trás, crescendo para baixo, e o sacro.
  - 4 cervicais (2,2 cm de largura, passo 3,4 cm), 6 torácicas (3,0 cm, passo 3,8 cm) e
    4 lombares (4,0 cm, passo 4,2 cm), com centros de z≈1,20 a z≈0,71.
  - **Sacro** triangular de 9 × 10 cm, de z≈0,68 a 0,58.
  - Ficam 1–2 mm acima do painel.
- `escapulario_franja`: 5 falanges de 4–5 cm, cada uma num fio de 1–2 cm, a cada
  ~5,5 cm da barra da frente.

São 20 ossos no pano, contra 36 na v1, todos em dois desenhos que se leem de longe.

### Props e acessórios
| Peça | Forma | Material | Cor | Técnica (osso) | Como conversa com a roupa |
|---|---|---|---|---|---|
| **Cajado** (haste, ponteira, amarras) | haste reta de freixo (~1,88 m, Ø 37/41 mm), ponteira de ferro, amarras de couro e arame | madeira, ferro, couro | `tinta_preta__madeira`, `ferro`, `tinta_preta__couro` | rígida, prender (RightHand, modelado na pose) | não muda; o crânio e o sino rimam com o capuz pela luz e pelo ferro escuro |
| **Crânio do Abade Ourique** + órbitas | crânio real com mandíbula presa por arame; topo em ~2,01 m | osso | `osso` + `espectral` | rígida, prender (RightHand) | não muda; ~35 cm acima do capuz |
| **Campainha de finados** | sino de ferro (Ø 9,3 cm) sob o queixo do crânio; boca em ~1,64 m | ferro fosco | `ferro` | rígida, prender (RightHand) | não muda |
| **Livro dos Defuntos** (capa, miolo, ferragens, runa, luz, fita) | códice de 20 × 28 × 9 cm **pendurado a prumo** da corrente, +72° em Z, topo em z≈0,87 e centro em z≈0,735, encostado na saia com 5–15 mm de folga | couro, madeira, pergaminho, ferro, seda | `tinta_preta__couro`, `osso__pergaminho`, `ferro`, `espectral`, `vermelho_rubrica` | rígida, prender (Hips) | fica **sob a manga pendente**: com o braço baixo, a cortina cobre o livro ("protege o livro com o antebraço", feito pelo pano) |
| **Corrente de biblioteca** | **V raso** entre as 2 argolas do cinto de couro (+160 e +250 mm), 2 elos de cada lado, argola do livro no fundo do V, toco de 2 elos partido | ferro | `ferro` | rígida, prender (Hips) | vira parte do cinto; o livro **pende** dela |
| **Tinteiro de chifre** + luz + pena | chifre preso pela tira na **argola do cinto** em -160 mm (~-64°), boca em z≈0,885 | chifre, ferro, couro, pena | `tinta_preta__chifre`, `ferro`, `tinta_preta__couro`, `espectral`, `osso__pena` | rígida, prender (Hips) | parte de cima do **cacho** da direita |
| **Crânio do peregrino** | crânio sem mandíbula num arreio de cordão, na **argola do cinto** em -265 mm (~-100°); centro em z≈0,76 | osso velho, corda | `osso__velho`, `cinza_mortalha__corda` | rígida, prender (Hips) | parte de baixo do cacho, ≥ 3 cm do tinteiro. O cacho da direita espelha o livro da esquerda sem ficar simétrico |
| **Rosário** | **3 voltas** no punho esquerdo (contas de 13–14 mm) + fio de ~28 cm com falange final | osso | `osso` | rígida, prender (LeftHand, modelado na pose) | forma um **punho de osso**, o único claro na manga escura, logo depois da boca da manga |
| **Almas (3)** | chamada (sob a palma), ombro (atrás do ombro esquerdo), chão (à frente-esquerda) | luz | `espectral` | rígida, prender (LeftHand, Spine2, Hips) | saem `alma_cranio` e `alma_baixa`: a área da cabeça fica limpa |
| Mão necrosada, pontas, veias, manchas | como na v1; a necrose começa na borda da manga | — | `necrose`, `tinta_preta__pele`, `espectral` | justa (casca) / rígida (veias) | a faixa de linho cinza liga o braço morto à roupa |

Total: **50 peças** no `design.json` (44 da v2 e 6 da armadura v3).

**Setores.**
- `modelador`: corpo, olhos, barba, todo o pano (camadas 1–9), corda, coluna e franja de
  ossos (seguem o pano), cascas das mãos e veias.
- `props`: tudo o que é rígido e preso a um osso (cajado, crânios, campainha, livro,
  corrente, tinteiro, pena, rosário, almas) e as **malhas-base de osso** (vértebra
  cervical, torácica e lombar, sacro e falange) para o Modelador.

## Paleta
**Escala de 4 valores e um acento.** Cada passo é ≥ 3× em luz linear, para separar as
peças vizinhas mesmo com luz rasante. Na v2 mudaram só 2 hex; as 10 chaves são as
mesmas.

| Valor | Chave | Hex | Linear | Onde (≈ % da figura) | Significado |
|---|---|---|---|---|---|
| **Preto** | `tinta_preta` | #1F1E24 | 0,014 | escapulário, forro do capuz, capa do livro, haste do cajado (~20%) | a tinta e a sombra: o ofício que virou rito |
| **Escuro (carvão)** | `habito` | **#3A393F** (era #2A2B32) | 0,042 | túnica, mangas, meias (~50%, onde o olho **descansa**) | o preto beneditino gasto por dois anos de covas |
| **Médio (cinza de cinza)** | `cinza_mortalha` | **#66635E** (era #4E535A) | 0,13 | capuz com mozeta, corda, faixa do braço, panos dos pés, barba (~20%) | a peça do abade e a mortalha; cinza de vela, levemente quente |
| **Claro** | `osso` | #CBBE9C | 0,52 | crânio do abade, coluna e sacro, franja, rosário, crânio do peregrino, folhas, pena (~5%) | relíquias limpas e devocionais |
| **Acento de poder** | `espectral` / `olhos` | #3DFFC4 / #B4FFE8 | emissivo (5 / 16) | olhos, órbitas, veias, runa, folhas, tinteiro, 3 almas (~2%) | a luz dos mortos: a única cor viva |
| Acento quente | `vermelho_rubrica` | #7A1C18 | — | **só** a fita do livro | o amor com que ele escrevia os nomes |
| Couro (v3) | `couro` | #4A352A | 0,042 | cinto, correias das ombreiras, braçadeira | o ofício do encadernador, quente e gasto |
| Suporte | `pele`, `necrose`, `ferro` | #8C8580, #5B6C7E, #8A8C90 | — | rosto e mão esquerda; mão direita; ferragens (metálico 1, escuro pela carepa na textura) | o vivo sem cor, o que morre primeiro, o bronze que foi enterrado |

Por que esses dois hex:
- **#66635E** é um cinza de cinza de vela, levemente quente. Fica no limite do
  "cinza-carvão" do roteiro e é o mais escuro que ainda se separa do carvão. O tom
  quente puxa contra o verde-azulado frio, então a temperatura também separa as peças.
- **#3A393F** continua "quase preto" contra qualquer fundo, mas sai do preto do
  escapulário: o painel aparece em vez de sumir.

**Vizinhos que precisam se separar:**
- forro **preto** no capuz **cinza**: a boca vira um buraco nítido, com os olhos no
  ponto de maior contraste;
- escapulário **preto** sobre a túnica **carvão**;
- ossos **claros** sobre o painel **preto**;
- corda **cinza** sobre a túnica **carvão**;
- mozeta **cinza** sobre a túnica **carvão**.

**Corda no cinza médio** (decisão aprovada): é mais escura que o osso e mais clara que
a túnica, e a cintura da ampulheta se lê pelo valor. **Se o usuário pedir, ela volta ao
carvão** (variante `habito__corda`, mesmo hex do hábito) e a cintura passa a ler só
pela forma.

**Teste de valor:** reduza o `preview.png` a 64 px de altura, em cinza. Têm que
aparecer 4 faixas (topo cinza, coluna preta, corpo carvão, pontos claros). A luminância
alvo no preview é:
- preto: 45–55;
- carvão: 75–90;
- cinza: 120–140;
- osso: acima de 185.

Esses alvos estão em `design.json → valores`.

## Superfícies e desgaste
**Pano limpo** (gosto do diretor). Saem a lama da barra, os furos de traça e os pingos
de cera. Ficam:
- os degraus de tom: desbotado leve no alto do capuz e na cauda, lustro nos cotovelos;
- o desgaste de quina com força 0,2 nas bordas;
- o **avesso** escuro, para a espessura do pano ler.

Todo o pano é **fosco**: rugosidade 0,95–0,97 e especular × 0,25. Hoje o reflexo do
ambiente lava os pretos.

| Material | Onde | O que conta |
|---|---|---|
| **Lã grossa** (`habito`) | túnica, mangas, saia, meias | o hábito que ele ainda veste, gasto, mas limpo |
| **Borda puída** (`habito__barra`) | ~6 cm de baixo da saia e bordas dos cortes | só desgaste de quina leve, **sem lama** (detalhe 0,85–1,0) |
| **Lã gasta** (`habito__gasto`) | túnica e manga pendente a ~8 cm do cotovelo esquerdo | o copista com os cotovelos na mesa (rugosidade ~0,72) |
| **Avesso da lã** (`habito__avesso`, novo) | lado de dentro da saia e da manga pendente | a espessura do pano na barra, nos cortes e na boca da manga (detalhe ~0,4) |
| **Lã feltrada** (`cinza_mortalha__la`) | capuz com a cauda e mozeta | a peça do abade, limpa, desbotada no alto |
| **Avesso da feltrada** (`cinza_mortalha__avesso`, novo) | lado de dentro da mozeta e da cauda | idem, no bloco cinza |
| **Linho de mortalha** (`cinza_mortalha`) | panos dos pés, faixa do braço | sobras dos enterros, encardido leve |
| **Corda** (`cinza_mortalha__corda`) | cinto, pontas, arreio do crânio | cânhamo peludo, mais escuro no nó |
| **Lã batida preta** (`tinta_preta`) | escapulário, forro do capuz | fosca e funda: a faixa preta e a boca do capuz |
| Couro, freixo, chifre, pele com tinta (`tinta_preta__*`) | livro, cajado, tinteiro, pontas dos dedos | como na v1 |
| **Ferro** | campainha, corrente, ferragens | como na v1: metal nas arestas, carepa e ferrugem no resto (`materiais_notas` 1) |
| **Osso limpo** (`osso`) | crânio do abade, **coluna e sacro**, **franja**, rosário | relíquias limpas, alisadas pelo toque |
| **Osso velho** (`osso__velho`) | crânio do peregrino | o único osso baço, com terra nas suturas |
| Pergaminho, pena, pele, necrose, seda, luz | como na v1 | — |

## Âncoras do roteiro → solução visual
| # | Âncora do roteiro | Solução v2 | Motivo de referência usado |
|---|---|---|---|
| 1 | Cajado alto com o crânio do Abade Ourique, órbitas acesas e campainha de ferro | não muda: haste reta à direita, crânio ~35 cm acima do capuz, órbitas `espectral`, sino de ferro fosco | **cajado com crânio** (concept art, pixel art, Arc Games) |
| 2 | Ossos dos 41 irmãos como relíquia: estola-escapulário com falanges e vértebras em fileiras ordenadas, rosário, crânio pequeno no cinto | o escapulário preto liso na frente leva a **franja de 5 falanges**; nas costas, a **fileira ordenada** virou **uma coluna de 14 vértebras e o sacro**; rosário em 3 voltas; crânio do peregrino no cacho da corda | **um ícone legível** em vez de muitos ossos pequenos (Diablo III: o osso precisa ler como osso na escala de jogo); **escapulário frente e costas** do hábito beneditino real; ossário de Évora e Sedlec |
| 3 | Capuz fundo e pontudo, rosto na sombra, olhos acesos | capuz baixo em ogiva com **cauda** de 32 cm (a "ponta" com caimento); forro preto em boca nítida no bloco cinza; olhos emissivos | **capuz com só os olhos brilhando**; *liripipe* medieval |
| 4 | Mão direita necrosada até o cotovelo, manga rasgada; esquerda viva com tinta | manga direita cortada justa 4 cm acima do cotovelo, com **faixa de linho cinza**; necrose, veias e pontas como na v1 | **partes do corpo "não humanas"**, só com cor e luz |
| 5 | Livro grande e escuro, acorrentado, runa e folhas acesas, tinteiro aceso | o livro **pende** da corrente, que dá 2 voltas na corda; tinteiro no nó da frente-direita | **grimório acorrentado** (Skyrim) + **ferragem presa no cinto, em cachos** (referência aprovada) |
| 6 | Hábito quase preto em farrapos na barra e nas mangas, mozeta esfarrapada, cinto de corda escura, pés em panos | túnica carvão com saia em **godê** e **cortes reais** (3–5) no lugar das tiras; manga pendente com 2 rasgos longos; mozeta com barra limpa e cortes; corda no cinza médio; pés em panos | **robe em farrapos** traduzido em **pano com peso e poucos rasgos de verdade** (Proko, estudo de panejamento; referência aprovada) |
| 7 | Pose de poder: costas curvas, olhar por baixo da aba, mão esquerda estendida chamando, direita no cajado | pose **não muda**; a manga pendente emoldura o gesto e a cortina fica sob o antebraço | **gesto de invocação** (wallpapers de soul fire) |
| 8 | Uma só cor de poder; vermelho-rubrica como único quente | `espectral` em olhos, órbitas, veias, runa, folhas, tinteiro e **3 almas** (o roteiro pede 3–5); vermelho só na fita. A cor de poder sobe por 3 pontos focais: cabeça → mão → livro | **uma cor espectral saturada sobre roupa escura**, agora sobre uma **escala de 4 valores** |

Três pontos focais, em ordem:
1. **Cabeça:** a boca preta no capuz cinza com os 2 olhos verdes, e ao lado o crânio do
   abade com as órbitas acesas (os dois pares de luz rimam).
2. **Mão que chama:** o punho claro do rosário, a alma sob a palma e a manga pendente
   emoldurando o gesto.
3. **Livro:** a runa e a fita vermelha logo abaixo da mão, na mesma vertical.

Nas costas, o foco é a linha cauda → coluna → sacro. O olho descansa na saia carvão,
no escapulário liso da frente abaixo do cinto e na parte de baixo do painel de trás.

O espírito Tomé não entra no modelo. Não há sangue, carne, ferida nem crânio
"expressivo". A runa usa só cruz e letras latinas.

## Notas para o Modelador
**Convenções:** frente = -Y, esquerda dele = +X, pés em z = 0. Corpo de 1,72 m em
T-pose. As coordenadas do `design.json` valem para a T-pose, salvo as peças "modeladas
na pose".

**Ordem (método do estúdio: peça por peça, de dentro para fora, no máximo 2 rodadas
por peça):**
1. Corpo, conferido antes de vestir.
2. Peças justas: `meias`, `habito_tronco` (4,5 mm), `manga_direita` (4,5 mm), cascas da
   mão (necrose a partir da borda da manga), `faixa_braco` e barba.
3. Pano simulado, na ordem das camadas, cada um colidindo com o de baixo:
   1. `habito_saia` (godê);
   2. `manga_esquerda` (pendente);
   3. `escapulario_frente` e `escapulario_costas`;
   4. `mozeta`;
   5. cauda do `capuz`.

   Simule em T-pose, com malha de 2–4 cm, dobra alta, 120–300 quadros parados, e
   aplique. Depois Solidify com material_offset para o avesso.
4. `capuz` pela receita do guia (§1, casca procedural) e `capuz_forro`.
5. `cinto_corda` com o nó a -40°, por cima do escapulário da frente e por baixo do de
   trás.
6. `escapulario_coluna` e `escapulario_franja` (malhas-base do Props), rígidos e com os
   pesos do ponto onde assentam.
7. Conferência: 4 vistas (frente, 3/4, **costas**, 3/4 de costas) e closes, em T-pose e
   na pose. Meça as folgas em mm por região, a perna × saia e escapulário (tolerância
   zero) e o embolo (< 8%), e termine com a lista honesta de pontos fracos.

**Essencial (não simplificar):**
1. A **ampulheta**: bloco cinza no topo, cintura da corda e godê.
2. **Capuz baixo com cauda**, boca preta e **olhos acesos visíveis de frente**.
3. **Escapulário preto** frente e costas, com a **coluna de vértebras e o sacro** nas
   costas.
4. **Manga pendente** à esquerda e **manga cortada com faixa** à direita.
5. **Cajado com crânio**, órbitas acesas e campainha, por fora do contorno.
6. **Livro** pendurado, com a runa, a fita vermelha e a corrente nas voltas da corda.
7. **As 11 cores usadas.** Atenção às pequenas: `vermelho_rubrica`, `olhos`,
   `necrose`.
8. **Armadura v3:** ombreiras em omoplata, cinto com fivela em ogiva e argolas, e
   braçadeira com janela (`armadura-v3.md`).

**Pode simplificar:** a barba, a pena, a ponteira, as tiras dos pés (basta a bota), o
arame do crânio e o nó com pontas da faixa do braço.

**Não incluir:** ponta no alto do capuz, bico em V na testa, dente de serra em
qualquer barra, lama, furos de traça, pingos de cera, Tomé, almas com rosto, sangue,
gancho, bronze, couro marrom claro, letras legíveis.

**Emissão:** `espectral` 5,0 e `olhos` 16, e nenhuma outra cor emite. A luz de
apresentação passa a ser a do guia (`design.json → apresentacao`): fundo #2A2D38 e
contraluz fria dos dois lados. O `silhueta.png` continua preto sobre branco.

**Pega do cajado e pose:** não mudam (ver `pose_notas`).

## Notas para o Animador
A pose de apresentação não muda. Os ossos secundários sim (`design.json →
ossos_secundarios`). São 41 extras, ou 93 ossos com os 52 Mixamo:

| Cadeia | Ossos | Pai | Situação | Notas |
|---|---|---|---|---|
| Barra | `sec_barra_*1..3` (24) | Hips | mantém os nomes | refazer posição e alvos sobre o godê; o escapulário da frente (abaixo da corda), a franja e as pontas da corda seguem a saia |
| Mozeta (costas) | `sec_capa_TE1`, `sec_capa_TD1` | Spine2 | **4 → 2** | as costas da mozeta só vão de z 1,38 a 1,22 (0,16 m); a cauda fica por cima |
| **Cauda do capuz** | `sec_capuz_1 → 2 → 3` | Head | **2 → 3** | 0,10 + 0,11 + 0,11 m, da raiz atrás do ápice (~1,62) à ponta (~1,30); desliza sobre a mozeta; aba do rosto 100% Head |
| **Manga pendente** | `sec_manga_E1 → 2` | LeftForeArm | **nova** | 2 × 0,14 m, para baixo (−Z em T-pose) a partir do meio do antebraço; pano pesado; colide com o tronco, a coxa esquerda e o livro; com o braço baixo cobre o livro |
| **Escapulário (costas)** | `sec_escap_T1 → 2 → 3` | Spine2 | **nova** | 0,30 + 0,34 + 0,36 m, de z 1,22 a 0,22; coluna e sacro rígidos; sempre por fora da saia e da corda |
| Livro na corrente | `sec_corrente_1 → 2 → sec_livro → sec_fita_1` | Hips | muda a posição | as 2 voltas ficam rígidas em Hips; a queda é curta (`sec_corrente_2` pode sair) |
| Crânio do peregrino | `sec_cranio_1` | Hips | muda a posição | nasce no nó (-40°), ~0,22 m; colide com a coxa direita |
| Campainha, rosário | `sec_campainha_1`, `sec_rosario_1` | RightHand, LeftHand | mantêm | — |

- O guia dá 37 extras como composição de referência, não como teto. Se o Diretor
  quiser segurar 89 ossos, corte nesta ordem: `sec_corrente_2`, `sec_escap_T3` e
  `sec_manga_E2`.
- No `venancio-cardo_mixamo.fbx`, os pesos voltam aos pais:
  - cauda → Head/Neck;
  - manga → LeftForeArm;
  - escapulário das costas → Spine2/Spine1 e, abaixo do cinto, os pesos da saia;
  - mozeta → Spine2.
- A colisão do pano **nunca** é desligada.
- **Idle:** a guarda da mão esquerda na corda continua valendo. A manga pendente
  agora cai sobre o livro quando o braço desce: é a outra mania do roteiro, feita pelo
  pano.

## Mudanças v2 → para cada setor
### Chaves do `design.json`
- **Mudaram:**
  - `paleta.habito` (#2A2B32 → #3A393F) e `paleta.cinza_mortalha` (#4E535A → #66635E);
  - `paleta_uso` (habito, cinza_mortalha, tinta_preta, osso, necrose, espectral);
  - `materiais.habito/cinza_mortalha/tinta_preta.rugosidade` (0,92/0,95/0,85 → 0,96);
  - `materiais_notas`, reescrito com 8 itens (o 1, do ferro, não muda);
  - `superficies`;
  - `silhueta.*`, `proporcoes.notas`, `altura_notas`, `humano.notas`, `pose_notas`
    (com um parágrafo v2 no início; ângulos iguais) e `limite_notas`.
- **Entraram:**
  - no topo: `versao_design`, `valores`, `apresentacao`, `pano`, `ossos_secundarios`
    e `ossos_secundarios_notas`;
  - em cada peça: `metodo` (`justa` / `rigida` / `solta_simulada` / `corpo`) e, no
    pano, `camada` (1–9);
  - variantes `habito__avesso` e `cinza_mortalha__avesso`.
- **Mudou o sentido:** `habito__barra` agora é só a borda puída, **sem lama**, nos ~6 cm
  de baixo (eram 15).
- **Saíram as peças:** `estola`, `estola_pontas`, `estola_ossos`,
  `estola_ossos_pontas`, `alma_cranio` e `alma_baixa`.
- **Entraram as peças:** `escapulario_frente`, `escapulario_costas`,
  `escapulario_coluna`, `escapulario_franja` e `faixa_braco`.
- **Peças que mudaram:**
  - `capuz`: cor `habito` → `cinza_mortalha__la`, forma nova com cauda e
    `subpartes.avesso_cauda`;
  - `manga_direita`: técnica `vestir` → `casca`, sem `subpartes`;
  - `manga_esquerda`: forma nova e `subpartes.avesso`;
  - `habito_saia`: forma godê e `subpartes.avesso`;
  - `mozeta`: forma nova e `subpartes.avesso`;
  - `habito_tronco`: afastamento e região (sem o braço direito);
  - `meias`: 3,5 mm;
  - `cinto_corda`: nó a -40°;
  - `mao_direita_necrose`: começa na borda da manga;
  - `cranio_cinto`, `rosario`, `livro_capa`, `corrente`, `tinteiro_chifre` e `pena`:
    posição ou forma;
  - `pes_panos`: só o desgaste.
- **Não mudaram:** `humano` (macros e alvos), `pose_apresentacao`, cajado, crânio do
  abade, órbitas, campainha, `alma_chamada`, `alma_chao`, `alma_ombro`, veias, livro
  (miolo, cantoneiras, runa, luz, fita) e `limite_triangulos`.

### Modelador (`modelo.py`)
1. **Túnica justa:** `habito_tronco` com `afastamento=0.015` → **0.0045**, e a região
   sem RightArm.
2. **Manga direita:** `manga_direita` deixa de ser tubo com farrapos e vira casca justa
   de RightArm até 4 cm acima do cotovelo, com borda crua. Entra a `faixa_braco`
   (casca a ~8 mm, `cinza_mortalha`).
3. **Saia:** `habito_saia` deixa de ser o cone com dentes e vira **Cloth em godê**,
   presa sob a corda, com barra limpa, 3–5 cortes reais e avesso. É a peça que mais
   tira o "plástico".
4. **Capuz:** `capuz` sai de `m["habito"]` para `PR.mat(m, "cinza_mortalha__la")`, com
   a geometria da receita do guia (superelipse, aba de 1,2 cm, ápice baixo) e a
   **cauda de 32 cm** simulada. A **mozeta** deixa de ser `casca(..., afastamento=0.03)`
   e vira Cloth com barra limpa.
5. **Escapulário:** saem `estola`, `estola_pontas`, `estola_ossos` e
   `estola_ossos_pontas` da lista do `montar_malha`. Entram `escapulario_frente`,
   `escapulario_costas`, `escapulario_coluna` e `escapulario_franja`. A frente, abaixo
   da corda, copia os pesos da saia; a coluna e a franja são rígidas e usam as
   malhas-base do Props.
6. **Manga pendente:** `manga_esquerda` vira Cloth, com cortina de ~28 cm e 2 rasgos.
7. **Corda e meias:** em `cinto_corda`, o nó passa para -40° (frente-direita), com as 2
   pontas. As `meias` passam a 3,5 mm. A `mao_direita_necrose` estende a zona até a
   borda da manga.
8. **Materiais de avesso:** crie `PR.mat(m, "habito__avesso")` e
   `PR.mat(m, "cinza_mortalha__avesso")` para o material_offset do Solidify (mesmo hex;
   o Materiais dá a textura).

### Props (`props.py`)
1. **Corrente:** refaça a malha (2 voltas na corda a ~+70° a +85°, queda de ~10–12 cm e
   toco partido) e a medição `R["corrente"]`.
2. **Livro:** pendurado a prumo (o −8° em X sai), +72° em Z, encostado na **saia nova**
   com folga de 5–15 mm. O centro fica em torno de (+0,33, -0,03, 0,80), mas meça.
3. **Tinteiro:** passa para o nó a -40° (boca em z≈0,95). Confira de novo a pena contra
   o antebraço direito (≥ 3 cm; incline até 25° para fora se precisar).
4. **Crânio do peregrino:** fica na ponta curta da corda, centro em z≈0,68 a ~-60°, ≥
   3 cm do tinteiro e com 5–15 mm de folga da saia.
5. **Rosário:** 3 voltas, contas de 13–14 mm, fio de ~0,28 m.
6. **Almas:** tire `alma_cranio` e `alma_baixa` da tabela `ALMAS`, de `poses_almas` e
   dos `posicionar`. Ficam 3.
7. **Malhas-base de osso para o Modelador:** vértebra cervical, torácica e lombar,
   sacro e falange, pela receita SDF (2–3 mm, órbitas e quinas vivas na textura). Elas
   precisam ser reconhecíveis de costas.

### Materiais (`materiais.py`)
1. **Pano fosco:** especular × 0,25 (Specular IOR Level ~0,125) em `habito`,
   `habito__barra`, `habito__gasto`, `habito__avesso`, `cinza_mortalha`,
   `cinza_mortalha__la`, `cinza_mortalha__avesso` e `tinta_preta`. A rugosidade vem do
   design (0,96). O bloco `materiais` do JSON só aceita `metalico`, `rugosidade` e
   `emissao`, por isso o especular fica no código.
2. **`habito__barra`:** sai `la_com_lama` e entra a lã com borda puída leve (detalhe
   0,85–1,0, sem `extra: "lama"`). Em `variantes_de_desgaste`, a faixa cai de 0,15 para
   **0,06** m e passa a incluir as bordas dos cortes.
3. **Novas variantes** `habito__avesso` e `cinza_mortalha__avesso`: mesmo hex, detalhe
   de cor constante ~0,4 (exceção ao piso de 0,75), aplicadas nas faces do
   material_offset.
4. **`habito__gasto`:** tire `manga_direita` do laço da linha ~169 (a manga direita não
   chega mais ao cotovelo). Em `uv_em_metros`, a manga direita continua no laço, mas é
   curta.
5. **Usos e limpeza:** atualize os `uso` (o capuz sai de `habito` e entra em
   `cinza_mortalha__la`; a estola vira escapulário; os ossos da estola viram coluna e
   franja). Tire o encardido forte do linho (`extra: "encardido"` → leve), a traça e a
   cera.
6. **Desgaste de quina** com força 0,2 nas bordas do escapulário, da mozeta, da cauda,
   da barra e da manga pendente.
7. **Apresentação:** use a luz do bloco `apresentacao` e meça a escada de valores no
   preview (`valores.alvo_preview_luminancia`).

### Animador (`animacao.py`)
1. Mapeie as novas peças:
   - o laço `("habito_saia", "estola_pontas", "estola_ossos_pontas", "cinto_corda")`
     vira `("habito_saia", "escapulario_frente" [abaixo da corda], "escapulario_franja",
     "cinto_corda")`;
   - `_vertices_da_peca(roupa, "capuz")` agora inclui a cauda: a cadeia passa a 3 ossos;
   - a `mozeta` cai para 1 osso por coluna.
2. Novas cadeias: `sec_manga_E1..2` (pai LeftForeArm) e `sec_escap_T1..3` (pai Spine2),
   com as colisões da tabela acima.
3. Refaça os alvos da barra sobre o godê e as posições do livro, da corrente e do
   crânio.
4. Mixamo FBX: devolva os pesos novos aos pais, como listado nas Notas para o Animador.

### Revisor
- Peças obrigatórias novas: os 4 `escapulario_*` e a `faixa_braco`.
- Não podem existir: estola, `alma_cranio` e `alma_baixa`.
- Confira:
  - a ampulheta no `silhueta.png`;
  - a coluna nas costas;
  - a escada de 4 valores no preview;
  - perna × saia e escapulário com 0 mm;
  - embolo < 8%;
  - o capuz sem ponta no alto, com os olhos visíveis.

### Para o Diretor (fora do Designer)
O `roteiro.md` (âncora 6) ainda fala em "farrapos na barra e nas mangas", "mozeta
esfarrapada" e "corda escura", e a âncora 8 fala no "debrum da estola". A v2 resolve
assim:
- os farrapos viram cortes reais;
- a mozeta fica limpa, com cortes;
- a corda fica no cinza médio;
- a estola virou escapulário.

Se o Roteirista quiser alinhar o texto, essas são as quatro frases.

## Histórico de correções
- **2026-12-22 — Armadura v3 ("a qualidade da roupa e armadura do seu necromante tá muito
  inferior").** O Templário original é rico por ter materiais diferentes lado a lado; Venâncio
  era quase só pano. O usuário aprovou peças próprias de osso, ferro e couro.
  - **Entram 6 peças:** `ombreira_esquerda`, `ombreira_direita`, `ombreira_correias`,
    `cinto_couro`, `cinto_argolas` e `bracadeira`.
  - **Materiais:** cor nova `couro` (#4A352A) e variantes `ferro__negro` e `osso__placa`.
  - **Props da cintura** passam da corda para as argolas do cinto; a corrente perde as 2 voltas na
    corda e o centro do livro desce de z≈0,80 para ≈0,735.
  - **Pano:** novo bloco `pano.reacao_a_armadura`.
  - **Rig:** 4 ossos `sec_ombro_*` (45 extras).
  - Capuz, cauda, escapulário, coluna, pose, cajado e rosto não mudam.
- **2026-12-21 — Design v2 aprovado ("capriche no design do personagem").** O usuário
  achou o personagem "muito plástico, parece que falta alguma coisa" e aprovou a
  proposta `design-v2.md` inteira (itens 1–7), com as três decisões da seção 7:
  - **capuz** baixo com cauda;
  - **estola** → escapulário preto liso na frente, com a coluna de vértebras nas costas;
  - **corda** no cinza médio. Ela pode voltar ao carvão se o usuário pedir.

  O que foi aplicado:
  - **Silhueta:** de triângulo com capuz em ponta para **ampulheta**: bloco cinza
    (capuz baixo com cauda e mozeta), cintura da corda e saia em godê.
  - **Assimetria nos braços:** manga pendente à esquerda; manga cortada com faixa e
    antebraço necrosado à direita.
  - **Costas:** a linha cauda → coluna de 14 vértebras → sacro, sobre o escapulário
    preto.
  - **Valores:** escala de 4 (preto, carvão, cinza, osso), com 2 hex novos (`habito`
    #3A393F e `cinza_mortalha` #66635E).
  - **Pano:** limpo e fosco (rugosidade 0,96, especular × 0,25), sem lama, traça nem
    cera, com avesso escuro e desgaste de quina 0,2.
  - **Técnica por peça:** justa, rígida ou solta simulada (`metodo` e `camada` no
    JSON), com as regras de pano do guia.
  - **Menos enfeite:** saem os 36 ossos da estola, a vértebra da nuca, 2 almas, os
    farrapos e o dente de serra.
  - **Props presos à roupa:** a corrente dá 2 voltas na corda e o livro pende dela; o
    tinteiro e o crânio formam um cacho no nó.
  - **Rig:** 41 ossos secundários. Entram a cauda (3 ossos), a manga (2) e o
    escapulário (3); a mozeta cai para 2 ossos.

  A pose, o cajado, a campainha, o crânio do abade e o rosto não mudam. Detalhes em
  "Mudanças v2 → para cada setor".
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
