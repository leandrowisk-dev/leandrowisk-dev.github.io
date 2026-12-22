**SUPERADO em 22/12/2026.** O personagem de hoje está em `design.md` e `design.json`; as fontes, em `referencias.md`. Fica só como registro.

# Venâncio Cardo: proposta de design v2

> **APROVADO em 21/12/2026 e aplicado em design.json/design.md.** O usuário aprovou a
> proposta inteira (itens 1–7). Decisões da seção 7: capuz baixo com cauda; a estola
> vira escapulário preto liso na frente com a coluna de vértebras nas costas; corda no
> cinza médio (pode voltar ao carvão se o usuário pedir). A especificação oficial
> agora é o `design.json`/`design.md`. Este arquivo fica como registro da proposta.

**Status original:** proposta do Designer. Se aprovada, só mudam 2 hex da paleta (as
10 chaves ficam) e a lista de peças muda nos pontos marcados abaixo.

**Pedido:** "capriche no design do personagem". O usuário acha o personagem "muito
plástico, parece que falta alguma coisa". O rosto só precisa não parecer manequim.

## 0. Diagnóstico (renders #18, `tpose.png`, comparação com o templário, costas)
| Sintoma | Causa | Técnica da referência que resolve |
|---|---|---|
| Lê como uma massa cinza só | hábito, estola, capuz e forro a 63–68 de luminância; mozeta a 89. Três valores colados | **blocos de valor grandes** (tabardo claro sobre armadura escura; no mago, capelo cinza sobre robe azul) |
| "Plástico", "balão" | tronco em casca a 1,5 cm; saia em cone rígido; mozeta e barra em dente de serra uniforme ("papelão") | **pano simulado** com peso, folgas do guia, **corte real** com poucos rasgos |
| Costas sem design | capuz em cone, mozeta serrilhada, uma vértebra solta na nuca, painel liso | **um motivo forte nas costas** (no templário, a cruz na capa), no eixo do corpo |
| Enfeite espalhado | 36 ossos pequenos nas duas tiras da estola leem como botões dourados | **poucos grupos legíveis**, o resto do pano descansa o olho |
| Props "pendurados" | livro, tinteiro e crânio presos em pontos soltos do cinto | **ferragem presa no cinto** e em **cachos**, com peso que se lê |

Nada da referência vira peça: sem cota, placa, cruz ou tabardo. O que vem dela é
contraste por blocos, pano com peso, motivo único nas costas e menos detalhe espalhado.

## 1. Silhueta
**Forma base: ampulheta alta e estreita.** No topo, um **bloco cinza** (capuz e
mozeta numa peça só, ~58 cm de largura). A cintura é marcada pela corda (~34 cm). A
saia abre em godê até ~72 cm na barra. O bloco cinza ocupa ~1/4 da altura. O corpo é
magro e justo e o volume vem só do pano. Não fica "gordo".

**Proporção capuz : mozeta : saia ≈ 1 : 1,2 : 3,5** (alturas na T-pose: capuz ~30 cm,
mozeta 28 cm nas laterais e 36 cm atrás, saia ~100 cm do cinto à barra).

**O capuz sem chifre.** O roteiro pede "capuz pontudo"; o diretor proíbe ponta no
alto da cabeça. Solução:
- de frente, um **arco ogival suave**, com o ápice só ~5 cm acima do crânio,
  arredondado;
- a "ponta" é uma **cauda de capuz** (*liripipe*, comum no séc. XIV) de ~32 cm, que
  cai para trás e desce pelas costas;
- de perfil, o capuz vira uma **gota deitada**: a ponta existe, mas tem caimento.

**Elemento assimétrico forte: os dois braços.** As roupas grandes continuam
simétricas (gosto do diretor). A assimetria fica nos braços:
- esquerdo (chama os mortos): **manga pendente** de lã que cai ~28 cm sob o antebraço
  estendido, como uma cortina;
- direito (o do cajado): **antebraço nu**, necrosado, com a haste reta.

De longe, a figura é uma **cortina de um lado e uma linha do outro**.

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
Em preto chapado ficam cinco sinais: ogiva do capuz, ombros redondos da mozeta,
cortina da manga esquerda, linha do cajado com o crânio e o sino, e a barra larga com
cortes. São três motivos de "necromante" (capuz, cajado com crânio, farrapos), e mais
o gesto.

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
De perfil há três camadas separadas: o escapulário da frente pende longe da barriga
(o tronco está curvado), a saia abre por baixo e a cauda do capuz desenha a coluna.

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
**Ponto focal das costas:** a linha cauda do capuz → coluna → sacro, clara sobre
preto, no eixo do corpo. Ela responde à pergunta "o que é isso de costas?" com
"um monge que carrega a espinha dos irmãos". Nas costas, o contorno é o mesmo da
frente; o desenho vem dos valores.

## 2. Camadas de roupa, de dentro para fora
Técnicas e números do `metodo-estudio.md` (justa, rígida, solta) e de
`tecnicas-referencia.md` §1–3. Medidas na T-pose, corpo de 1,72 m.

| # | Peça | Material | Valor | Técnica | Forma e medidas | Situação |
|---|---|---|---|---|---|---|
| 1 | Meias | lã | carvão | **justa** (casca 3,5 mm) | perna inteira | fica |
| 2 | Panos dos pés | linho de mortalha | cinza | justa + tiras (como hoje) | bota de pano com tiras em oito | fica; só muda a cor |
| 3 | **Túnica (hábito)** | lã grossa em sarja | **carvão** | tronco **justa** (casca **4–5 mm**, não 15); saia **solta simulada**, presa em 2–3 fileiras no cinto (o cós segue a pele do cinto) | saia em **godê** (barra ~2× a cintura), frente a 5 cm do chão e atrás a 3 cm; **barra limpa** com 3–5 **cortes reais** de 10–28 cm, nas laterais e atrás | **muda**: acabam o balão do tronco e o dente de serra da barra |
| 4 | Manga esquerda | lã | carvão | **solta simulada**, presa no meio do braço | boca larga (raio ~13 cm), cai ~28 cm sob o antebraço estendido, com a ponta de baixo alongada; 2 rasgos longos (~15 cm) | **muda**: hoje é um cone com fiapos |
| 5 | Manga direita | lã | carvão | justa até a borda | termina 4 cm acima do cotovelo, com a borda crua; **faixa de linho cinza** (4 cm, 2 voltas) amarrada na borda, marcando onde a necrose começa | **muda**: entra a faixa, saem os farrapos curtos |
| 6 | **Escapulário-relicário** (substitui a estola) | lã batida preta e fosca | **preto** | **solta simulada**, presa na linha dos ombros sob a mozeta; espessura 4 mm com parede na barra | painel de **28 cm** de largura, frente e costas. **Frente:** a corda passa **por cima** e o painel termina em ~0,45 m, com uma **franja de 5 falanges**. **Costas:** a corda passa **por baixo**, o painel cai livre até ~0,22 m e leva a **coluna de vértebras** | **entra**; saem a estola de duas tiras, as pontas em V e os 36 ossos |
| 7 | Cinto de corda | cânhamo | cinza | como hoje (pesos da saia) | o **nó passa para a frente-direita** (~-40° no anel), com 2 pontas até ~0,62 m; é ali que se prendem o tinteiro e o crânio | **muda** a posição do nó |
| 8 | **Capuz com mozeta** (uma peça: o capuz do Abade Ourique) | lã feltrada | **cinza** | capuz: **casca** pela receita do guia; a cauda e a mozeta são **solta simulada**, presas no decote | **Capuz:** volume de 2,6–3,8 cm em volta da cabeça; abertura em **superelipse** (topo reto, sem bico em V) avançando ~4 cm sobre a testa, com aba enrolada de 1,2 cm; ápice ~5 cm acima do crânio; **cauda de 32 cm** (9 cm na raiz e 3 cm na ponta) caindo nas costas até ~1,30 m. **Mozeta:** ~58 cm de ombro a ombro; na frente fecha em ponta redonda até ~1,30 m; nas laterais vai até o meio do braço; atrás desce até ~1,22 m; **barra limpa** com 3 cortes na frente e nas laterais e 2 atrás (6–14 cm) | **muda**: saem o cone, a aba-prateleira, a mozeta serrilhada e a cor fria |
| 9 | Forro do capuz | lã preta | **preto** | parte de dentro da casca do capuz (Solidify 4 mm) | aparece só na abertura | fica |

**Regras de camada** (guia §1):
- folga de 1,4–2,4 cm entre camadas, e a de cima colide com a de baixo;
- a perna **nunca** atravessa a saia nem o escapulário;
- a lã dobra largo (rigidez de dobra alta) e o embolo fica abaixo de 8%;
- a parte de dentro do pano sai com a cor × 0,4, para a espessura ler na barra e nas
  mangas.

**Ossos que ficam com o Modelador** (seguem o pano já assentado):
- **coluna das costas:** 14 vértebras, sendo 4 cervicais (2,2 cm de largura), 6
  torácicas (3,0 cm) e 4 lombares (4,0 cm), mais um **sacro** triangular de 9 × 10 cm;
  passo de 3,4 a 4,2 cm, de ~1,20 m a ~0,70 m. Ficam 1–2 mm acima do painel, com os
  pesos do painel;
- **franja da frente:** 5 falanges de 4–5 cm pendendo da ponta do escapulário.

São 20 ossos no pano, contra 36 hoje, todos em dois desenhos que se leem de longe.

## 3. Valores e contraste
Escala de 4 valores e um acento. Cada passo é ≥ 3× em luz linear, para separar as
peças vizinhas mesmo com a luz rasante. **Mudam só 2 hex**; as chaves continuam as
mesmas.

| Valor | Chave | Hex | Linear | Onde (≈ % da figura) |
|---|---|---|---|---|
| **Preto** | `tinta_preta` | #1F1E24 (fica) | 0,014 | escapulário, forro do capuz, capa do livro, haste do cajado (~20%) |
| **Escuro (carvão)** | `habito` | **#3A393F** (era #2A2B32) | 0,042 | túnica, mangas, meias (~50%: é onde o olho **descansa**) |
| **Médio (cinza de cinza)** | `cinza_mortalha` | **#66635E** (era #4E535A) | 0,13 | capuz com mozeta, corda, faixa do braço, panos dos pés (~20%) |
| **Claro** | `osso` | #CBBE9C (fica) | 0,52 | crânio do abade, coluna, franja, rosário, crânio do peregrino, folhas do livro (~5%) |
| **Acento de poder** | `espectral` / `olhos` | #3DFFC4 / #B4FFE8 (ficam) | emissivo | olhos, órbitas, veias, runa, tinteiro, 3 almas (~2%) |
| Acento quente | `vermelho_rubrica` | #7A1C18 (fica) | — | fita do livro (opcional: linha das costuras da coluna, só na textura) |
| Suporte | `pele` #8C8580, `necrose` #5B6C7E, `ferro` #8A8C90 | (ficam) | — | rosto, mãos, ferragens |

Por que esses dois hex:
- **#66635E** é um cinza de cinza de vela, levemente quente. Fica no limite do que o
  roteiro chama de "cinza-carvão" e é o mais escuro que ainda separa do carvão. O
  quente puxa contra o verde-azulado frio, e a temperatura também separa as peças.
- **#3A393F** continua "quase preto" contra qualquer fundo, mas sai do preto do
  escapulário, então o painel aparece em vez de sumir.

Vizinhos que precisam se separar:
- forro **preto** dentro do capuz **cinza**: a boca do capuz vira um buraco nítido, e
  os olhos verdes ficam no ponto de maior contraste da figura;
- escapulário **preto** sobre a túnica **carvão**: a faixa vertical de frente e de
  costas aparece;
- ossos **claros** sobre o painel **preto**: a coluna se lê a 20 m;
- corda **cinza** sobre a túnica **carvão**: a cintura se lê;
- mozeta **cinza** sobre a túnica **carvão**: o bloco do topo se lê.

**Pano limpo:** sai a lama da barra, os furos de traça e os pingos de cera. Ficam os
degraus de tom (desbotado leve no alto do capuz, lustro nos cotovelos) e o desgaste de
quina com força 0,2.

**Teste:** reduza o `preview.png` a 64 px de altura, em cinza. Têm que aparecer 4
faixas (topo cinza, coluna preta, corpo carvão, pontos claros). Alvo de luminância
no preview: preto 45–55, carvão 75–90, cinza 120–140 e osso acima de 185.

## 4. Hierarquia de detalhe
**Três pontos focais**, em ordem:
1. **Cabeça.** Boca preta no capuz cinza com os 2 olhos verdes, e ao lado o crânio do
   abade com as órbitas acesas. Os dois pares de luz rimam.
2. **Mão que chama.** O rosário em 3 voltas faz um punho claro, a alma verde sobe sob
   a palma e a manga pendente emoldura o gesto.
3. **Livro.** A runa verde e a fita vermelha, logo abaixo da mão, na mesma vertical.
   Mão, alma e livro formam uma corrente de luz do lado esquerdo.

**Nas costas:** a linha cauda → coluna → sacro.

**Onde o olho descansa:** a saia carvão (a maior área, sem ossos e sem farrapos
picados), o escapulário da frente abaixo do cinto (liso até a franja) e a parte de
baixo do painel de trás.

**Sai** (enfeite espalhado):
- as 36 falanges e vértebras da estola e as 2 pontas em V;
- a vértebra solta da nuca;
- `alma_cranio` e `alma_baixa` (ficam 3 almas: chamada, ombro e chão; o roteiro pede
  de 3 a 5);
- os farrapos da manga direita;
- o serrilhado da mozeta e da barra.

## 5. Props e roupa conversando
| Prop | Como entra no desenho |
|---|---|
| **Ossos da estola** | Viram a **coluna das costas** e a **franja da frente**: o relicário dos irmãos é a espinha que ele carrega. A ponta da cauda do capuz aponta para a primeira vértebra, e com isso o capuz, a coluna e o painel formam um eixo só. |
| **Corrente do livro** | **Duas voltas em volta da corda** no quadril esquerdo, depois desce até a argola do livro, com o toco partido. A corrente vira parte do cinto e o livro **pende** dela (o peso se lê) em vez de flutuar ao lado da saia. |
| **Livro** | Fica embaixo da manga pendente esquerda. Quando o braço baixa, a manga cobre o livro: é o "protege o livro com o antebraço" do roteiro, feito pelo pano. |
| **Tinteiro e crânio do peregrino** | **Um cacho só**, no nó da corda à frente-direita: o tinteiro preso no nó e o crânio na ponta de uma das pontas da corda. Os dois lados ficam espelhados sem ficar simétricos: o livro grande à esquerda, o cacho menor à direita. |
| **Rosário** | 3 voltas no punho esquerdo formam um **punho de osso**. É o único claro na manga escura e marca a mão viva. |
| **Faixa de linho no braço direito** | Mesmo cinza da mozeta: liga o braço morto à roupa e separa a manga carvão da pele azul. |
| **Cajado** | Fica como está. O crânio e o sino já conversam com o capuz pela rima de luz e pelo ferro escuro. |

## 6. Mudanças por setor, em ordem de impacto
### Modelador
1. **Túnica:** o tronco passa a justo (casca 4–5 mm) e a saia vira godê simulado e
   presa no cinto, com barra limpa e 3–5 cortes reais. *Por quê:* o balão e o dente de
   serra são a maior parte do "plástico".
2. **Capuz com mozeta numa peça, em cinza:** capuz pela receita do guia (superelipse,
   aba de 1,2 cm, ápice baixo e cauda de 32 cm); mozeta simulada com barra limpa.
   *Por quê:* cria o bloco médio do topo, a boca preta legível e o início do eixo das
   costas, e acaba com o cone.
3. **Escapulário-relicário de 28 cm, frente e costas:** substitui a estola. Na frente
   a corda passa por cima; atrás, por baixo. *Por quê:* é a faixa preta que separa os
   valores e o suporte do motivo das costas.
4. **Coluna de 14 vértebras com sacro nas costas e franja de 5 falanges na frente;**
   saem os 36 ossos e a vértebra da nuca. *Por quê:* os ossos ficam num desenho
   legível; menos enfeite.
5. **Manga esquerda pendente simulada e manga direita cortada com a faixa de linho.**
   *Por quê:* é a assimetria forte e emoldura o gesto.
6. **Nó da corda à frente-direita**, com as pontas para o cacho. *Por quê:* agrupa os
   props da direita.

### Props
1. **Corrente:** 2 voltas na corda à esquerda, depois desce ao livro (malha e cadeia
   `corrente_01..03` refeitas). *Por quê:* o livro passa a pender do cinto.
2. **Tinteiro e crânio do peregrino** presos no novo nó (cadeia `cranio_cinto` na
   ponta da corda). *Por quê:* um cacho no lugar de dois pontos soltos.
3. **Malhas-base de osso para o Modelador:** vértebra cervical, torácica e lombar,
   sacro e falange, feitas pela receita SDF (2–3 mm, órbitas e quinas vivas na
   textura). *Por quê:* é o motivo principal das costas; a forma precisa ser
   reconhecível.
4. **Rosário em 3 voltas**, com contas de 13–14 mm. *Por quê:* o punho claro tem que
   ler de longe.
5. **Almas: 5 → 3** (saem `alma_cranio` e `alma_baixa`). *Por quê:* limpa a área da
   cabeça.

### Materiais
1. **Especular do pano × 0,25 e rugosidade de 0,95–0,97** em toda a lã. *Por quê:*
   hoje o reflexo do ambiente lava os pretos (forro 63 e hábito 68), e a separação de
   valor some.
2. **Os 2 hex novos** (`habito` #3A393F e `cinza_mortalha` #66635E) e a medição da
   escada no preview, com os alvos da §3. *Por quê:* é o contraste pedido, conferido
   em número.
3. **Limpar:** tirar a lama de `habito__barra` (fica só a borda puída leve), os furos
   de traça e a cera. *Por quê:* o diretor prefere pano limpo; a lama era a única
   coisa clara na barra e puxava o olho para o chão.
4. **Lado de dentro do pano × 0,4** e desgaste de quina 0,2 nas bordas do escapulário
   e da mozeta. *Por quê:* a espessura e a borda se leem; o pano deixa de parecer
   chapa.
5. **Apresentação** com a luz do guia (§6: fundo #2A2D38, contraluz fria dos dois
   lados). *Por quê:* figura escura em fundo claro achata, e a contraluz recorta o
   capuz, a manga e a barra. Opcional: costura das vértebras em linha
   `vermelho_rubrica`, só na textura.

### Animador (só aviso)
A pose não muda. A manga pendente e o escapulário da frente vão balançar com o
gesto; a colisão do pano nunca é desligada.

## 7. Conflitos com o roteiro e o design atual (para o Diretor decidir)
1. "Capuz pontudo" (roteiro) × "sem ponta no alto" (diretor): resolvido com a ogiva
   baixa e a cauda caída. A leitura "pontudo" vem do perfil e da cauda.
2. A estola "passa por baixo do cinto" (design) e tem "fileiras ordenadas" (roteiro):
   vira escapulário, com a corda por cima na frente e por baixo atrás, e a fileira
   ordenada passa a ser a coluna das costas.
3. "Cinto de corda escura" (roteiro): a corda fica no cinza médio (#66635E), mais
   escura que o osso mas mais clara que a túnica. Se o Diretor preferir, ela volta ao
   carvão e a cintura passa a ler só pela forma.

## 8. Prompts para o FLUX (inglês)
O FLUX não usa negative prompt: os "sem" já estão no texto. As cores vão por nome; o
hex ajuda pouco, mas não atrapalha.

**DNA (cole em qualquer prompt novo):**
`gaunt 50-year-old medieval Benedictine monk necromancer, Portugal 1350, lean body; ash-grey felted wool hood joined to a short shoulder cape, the hood has a soft rounded ogive top with no spike and a long hood tail falling down his back; deep black face opening, face in shadow with only two glowing teal eyes and a sparse grey beard; fitted charcoal wool habit with a full heavy ankle-length skirt, clean fabric, cleanly cut hem with a few real tears; a matte black scapular panel hanging front and back, the back panel carries a single column of ivory vertebrae ending in a sacrum; ash hemp rope belt; left arm with a wide hanging sleeve and a bone rosary wrapped three times around the wrist; right forearm bare, blue-grey dead skin with thin glowing teal veins and black ink-stained fingertips, holding a tall straight blackened ash-wood staff topped with an ivory human skull with glowing teal eye sockets and a small dark iron bell under its jaw; thick black leather book with iron corners and a glowing teal sigil hanging from the rope by an iron chain on his left hip, one thin rubric-red silk ribbon; dark horn inkwell and a small old skull hanging from the rope knot on his right hip; feet wrapped in ash-grey linen strips; palette: charcoal, matte black, ash grey, old ivory bone, one teal spectral glow, one small rubric red`

**Front (frente, model sheet):**
```
Full-body character concept art, front view, standing straight, arms relaxed, plain light grey studio background, soft key light from front-left and cool rim light from behind, realistic 3D render style, AAA game character sheet. [DNA]. Strong readable silhouette: ash-grey hood and cape block on top, black scapular stripe down the center, charcoal habit flaring into a wide clean hem. No armor, no chainmail, no metal plates, no cross emblem, no wizard hat, no horn-like hood tip, no zigzag paper-cut hem, no gore, no gold, no purple.
```

**3/4 (pose de chamado):**
```
Full-body character concept art, three-quarter view from his left, slightly hunched copyist posture with the neck pushed forward, eyes glowing from under the hood, left arm extended forward and to the side with the palm down and fingers half open, a small shapeless teal flame rising under the palm, the wide left sleeve hanging like a curtain under the forearm, right hand gripping the straight staff vertically, short step with the left foot forward, plain light grey studio background, cool rim light, realistic 3D render style. [DNA]. Layers clearly separated: ash-grey hood cape, black scapular hanging away from the bent torso, charcoal skirt with heavy wide folds. Clean cloth, no mud. No armor, no cross, no horn-like hood tip, no gore.
```

**Costas:**
```
Full-body character concept art, back view, standing, plain light grey studio background, cool rim light outlining the hood and hem, realistic 3D render style. [DNA]. The back is the focal design: the hood tail falls down the center of the back onto a long matte black scapular panel, which carries one vertical column of fourteen ivory vertebrae growing larger downward and ending in a triangular sacrum, neatly stitched like an ossuary relic; the rope belt passes under the panel; the skirt flares into a wide clean hem with two real tears; the staff with the skull rises beside him. No cross, no cape emblem, no spikes, no gore, no zigzag hem.
```

**Estudo de valor (opcional, para conferir a §3):**
```
Same character, front view, grayscale value study, flat lighting, four clear value groups: black scapular, charcoal habit, ash-grey hood and cape, ivory bones; only the eyes and the skull sockets glowing.
```

## Fontes desta rodada
- Proko, estudo de panejamento (grupos de valor: muito escuro, pouco médio e um claro
  pequeno no foco): https://www.proko.com/lesson/batman-drapery-studies
- Creative Bloq, silhueta e espaço negativo na roupa: https://www.creativebloq.com/art/character-design/how-to-design-instantly-recognisable-characters-using-strong-silhouettes
- 80.lv, silhueta e contraste em arte de personagem: https://80.lv/articles/studying-character-art-silhouette-and-contrast
- Hábito beneditino (túnica, cinto, escapulário frente e costas, capuz; a cuculla
  como veste larga de coro): https://www.archive.osb.org/gen/habit.html ·
  https://en.wikipedia.com/wiki/Scapular · https://aleteia.org/2017/07/11/a-basic-field-guide-to-monastic-habits/
- Blasphemous: penitente lido por um único ícone forte e pelo vocabulário de
  irmandade (capirote, cíngulo), sem copiar peça: https://blasphemous.fandom.com/wiki/The_Penitent_One ·
  https://blog.eu.playstation.com/2019/09/09/the-creator-of-brutal-platformer-blasphemous-out-this-week-on-ps4-reveals-its-real-world-inspirations/
- Diablo III, Q&A dos efeitos do Necromante: a lança de osso do conceito "não lia
  como osso" no jogo, ou seja, a forma do osso precisa ser legível na escala de jogo
  (vale para a coluna): https://blizzpro.com/?p=69359
- Elden Ring, classe Prophet (robe de monge, cinto de corda, um objeto marcante no
  pescoço: poucos motivos fortes): https://pcgamer.com/uk/five-elden-ring-classes-revealed
- Referência interna aprovada: pranchas do templário e do mago (blocos de valor,
  capelo cinza sobre robe escuro, motivo único nas costas, barra em godê), em
  `estudio/guias/tecnicas-referencia.md`.

O que foi aproveitado: o escapulário frente e costas (história real) como suporte do
motivo; a coluna de vértebras como **um** ícone legível, no lugar de muitos ossos
pequenos; e os grupos de valor. Não foi copiada nenhuma peça de jogo.
