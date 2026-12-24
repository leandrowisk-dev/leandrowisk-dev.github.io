# Venâncio Cardo: segunda família de peças, nível 1

Seis peças que trocam nos mesmos encaixes da primeira família (`../kits.md`) e se misturam com ela, uma a uma. Corpo, hábito, capuz,
mozeta, saia, livro e ações não mudam. Para máquina: [`design-familia-2.json`](design-familia-2.json).
Convenções do `../kits.md`: frente = -Y, esquerda dele = +X, medidas em mm, alturas em m; na arma, z a partir da ponteira.
**Números de papel:** nada foi modelado nem renderizado. Tela a 52°, 17 mm por pixel.

## 1. A ideia
**"O que sobrou da mesa."** A primeira família é o coveiro: couro, ferro, osso, coisa que protege. A segunda é o copista que ficou sozinho, que
continua a cumprir a regra sozinho e ao contrário: escreve, jejua e reza torto. Tudo é **linho, pele de carneiro, crina e madeira
passada na cinza**. Nada protege; tudo pesa, pica ou limpa.

| | Família 1 | Família 2 |
|---|---|---|
| Matéria | couro, metal, osso | linho cru, pelego, crina, freixo |
| Valor | escura sobre pano médio | **clara e fosca, com uma única peça preta: o cilício** |
| Forma | placas e degraus | envolve: touca, gola, manga, barra |
| O que prende | rebite, fivela | nó, ponto, alfinete |
| Luz | nenhuma nos níveis 1 e 2 | só o risco da vara |

**O nível continua a ler-se:** cada peça leva **uma nota do metal do nível** (no 1, bronze fosco #7D6238), pequena.

## 2. Como o jogador vê que trocou
| Encaixe | Família 1, níveis 1 a 3 | Família 2 | O que muda na tela |
|---|---|---|---|
| Arma | haste escura; cabeça em placa, escada ou V | **vara clara de cima a baixo**; cabeça estreita, em folha aberta, com luz por dentro | um risco claro de ~78 px onde havia um escuro; cabeça de 9 × 13 px em vez de 12 a 20 de largo |
| Cabeça | aro escuro em volta do capuz | **o alto do capuz fica branco** | uma mancha clara de 13 × 11 px em vez de um anel de 2 |
| Peito | dois ombros em degrau, trilho nas costas | **uma gola preta e felpuda, redonda**; duas cordas claras nas costas | somem as quinas; anel escuro de 34 × 18 px |
| Braços | cano curto, castanho ou de metal | **manga clara até perto do cotovelo**, manchada de tinta | 10 × 5 px claros no braço direito; antes, 7 × 5 escuros |
| Pernas | duas asas na cintura | **cintura limpa e barra clara e grossa no chão** | uma faixa de 44 × 5 px em baixo: a troca mais visível de todas |
| Pés | biqueira escura | sola clara, pé de pano à vista | 5 × 3 px, só ao andar. **Fraco: a tela de peças tem de o mostrar** |

**Vestida inteira, de cima:** claro (touca), preto (gola), carvão (hábito), claro (barra). Quatro anéis, um dentro do outro. A família 1
inteira é um losango escuro com ombros.

**Contraste** (luminância linear; chão 0,03 a 0,05): linho 0,56 e pelego 0,38 sobre mozeta 0,17 e hábito 0,04; crina 0,03 sobre a
mozeta; vara 0,36.

## 3. As peças

### Arma: Vara de cinza
**Contorno: uma folha aberta em cima.** O pau com que ele remexia a cinza das velas de finados, para fazer a tinta. O fogo rachou-o ao
meio e a racha ficou acesa: é dali que ele queima.
- **Haste:** a haste torta da família, mesma curva e mesmos diâmetros (`../cajado.md`, 3.1), **sem talhos**. Freixo esbranquiçado de cinza
  #A8A296; o fundo do veio e os nós, carvão #26221F. A ponteira é a própria madeira, queimada, com base em **z 0**.
- **Pega:** Ø 37, de 1066 a 1246, em linho enrolado, encardido no meio.
- **Colar:** 7 voltas de corda, z 1795 a 1840, Ø 50. Um alfinete de bronze de 34 atravessa-o.
- **Cabeça:** duas metades da mesma madeira, no plano girado do báculo (x = 0,82·u; y = -0,57·u):

| Metade | Centro (u, z) | Secção |
|---|---|---|
| de fora, inteira | (-12, 1840) (-50, 1878) (-80, 1938) (-84, 1995) (-64, 2058) (-30, 2110) (-6, **2145**) | 26 × 20 na base, 12 na ponta |
| do lado do corpo, partida | (12, 1840) (44, 1874) (70, 1928) (74, 1983) (58, 2038) (32, 2076) | igual; acaba em lasca |

- Vazio de dentro: ~134 no mais largo e 200 de altura. Raio até 97 (limite 178); topo a 2145 (limite 2150). As duas pontas não se tocam: vão de 60.
- **O risco aceso** (#3DFFC4, força 3,0): sobe a frente da haste de z 1290 a 1795, com 5 a 8 de largo e 4 de fundo, torto e com três
  falhas; passa por trás da corda e forra a face **de dentro** das duas metades, 10 de largo, de z 1860 a 2060. É a única luz da família.
- **Sino:** o de hoje, em bronze fosco, no mesmo ponto (0, -72, 1790) e no mesmo osso `sec_campainha_1`. O gancho é um toco de galho nos pontos
  do gancho de hoje. Um pano de linho atado cobre-lhe a metade de cima, de z 1700 para cima; a boca fica livre e o som é o mesmo.
- **Sem crânio:** como nos níveis 1 e 2. Quem jejua por conta própria não quer juiz.
- **Ações:** pega, ponteira, altura e osso são os do báculo; servem as de hoje e `attack_blade`, `burst` e `order`. O ponto de onde sai o efeito
  é **(0, 0, 1985)**, o meio da folha, perto do crânio de hoje (z 1966). A cabeça é mais estreita que todas: folga-se mais do ombro.

### Cabeça: Coifa
A touca de linho que se usava debaixo do capuz, posta **por cima**: já ninguém lhe diz que está errado.
- **Touca:** acompanha o alto do capuz, 5 por fora, 3 de espessura. Da frente (25 atrás da beirada) até z 1,675 dos lados e 1,640 na nuca:
  só onde o capuz é 100% `Head`. Quatro gomos; três costuras da testa à nuca, em relevo de 3, com ponto escuro. Beira virada de 12.
- **Nuca:** nó chato de 40 × 24 e duas pontas de 60, coladas ao capuz, até 10 de altura. Um alfinete de bronze.
- **Boca atada:** no lugar da meia-máscara, uma tira de linho de 36 passa sobre a boca, dentro do capuz, a 5 da pele. É o jejum e o silêncio,
  e é o que ele fez ao crânio do abade. Fica 14 ou mais abaixo dos olhos; a barba sai por baixo.
- Linho #CFC4A6, mais sujo na testa #A3946F. Sem cruz e sem letra.

### Peito: Cilício
A camisa de crina que se veste por penitência, escondida, contra a pele. Ele usa-a **por fora**, para os mortos a verem.
- **Gola de crina:** anel sobre a mozeta, a 15 da descida do capuz, até 35 acima da barra dela. 5 de altura na nuca (|x| até 100, z 1,39 a
  1,50), 12 nos ombros. **Sem ombreira nenhuma.** Aberta à frente num corte de 60, atado com dois cordões.
- **Franja:** 22 mechas opacas em cunha, de 15 a 25, desiguais. Sobram ao menos 10 de mozeta clara à volta: é ela que recorta o preto.
- **Tecido:** trama grossa de crina, fio de 4, com pelos soltos na textura; #3A3028, pontas #6A5A48.
- **Costas:** a **coluna de 14 vértebras e o sacro ficam**, em osso cru, sem trilho. De cada lado, a 32 do eixo, desce uma corda clara Ø 8 com
  nós de 14: **21 à esquerda e 20 à direita, 41**, um por irmão. É a disciplina com que ele reza, e ele contou-os.
- **Peito:** um pedaço de pergaminho dobrado, 44 × 70, preso à gola por um alfinete de bronze, em z 1,295 a 1,365. A letra não se lê: é a
  carta do bispo que o manda explicar-se, sem resposta.

### Braços: Mangas de copista
O resguardo de linho que se enfia por cima da manga para não arrastar a tinta.
- **Par:** de 22 a 190 acima do punho, 5 de folga ao meio e justas nas duas bocas; até 14 de altura, com quatro dobras em volta. Param a
  mais de 45 do cotovelo e não tocam a faixa de linho.
- **Direita:** a mesma janela no dorso, 24 × 84, agora um rasgo atado com cordão cruzado: a veia acesa continua a ver-se. Boca do punho preta
  de tinta até 40, com o desenho de quem arrasta a mão. Alfinete de bronze.
- **Esquerda:** sem janela, com três provas de pena (riscos curtos, nunca letras). Vive dentro da manga larga; não toca o terço.
- Linho #CFC4A6; tinta #1F1E24.

### Pernas: Barra pesada
Pele de carneiro com a lã, a que ia ser pergaminho, cosida à volta da saia. Aquece e pesa.
- **Faixa:** da barra da saia até z 0,195, 10 por fora em baixo e 6 em cima, borda de cima irregular (±8). Vira 3 para dentro por baixo, sem
  descer abaixo da barra. Segue as 14 pregas e os 2 cortes de trás. Acaba 30 abaixo do escapulário das costas (z 0,229).
- **Chumbos:** 14 selos Ø 36 × 6, um na crista de cada prega, a z 0,085: das cartas do bispo a que ele não respondeu. **Alfinete de bronze** a
  fechar atrás.
- Lã curta de 12, na textura, #B3A585; pontas #C9BB9A, chão #6E6048. Chumbo #7C7F82, baço. Ponto grande de linho na borda de cima.
- **Esta peça é pano sobre pano, e abre uma exceção** à regra "nada sobre a saia" do `../kits.md`: a regra vale para placa rígida. Aqui não há
  nada rígido: **cada vértice copia os pesos do ponto da saia por baixo** (`Hips`, coxas, `sec_barra`). O chumbo leva os pesos de um ponto só.
- A cintura fica como no nível 0: corda, cinto e argolas.

### Pés: Sandálias
Sola de freixo de 12, com a beira 14 por fora da bota de pano, que fica. Duas correias de corda em X no peito do pé e uma em volta do
tornozelo, com nó. Dedos de pano à vista. Sola #8C7C60, corda #8F7F62, uma tacha de bronze. Divisão da sola em `Foot` e `ToeBase`,
como nas Botas. É penitência: no inverno da serra, ninguém anda assim.

## 4. Misturar sem furar
| Encontro | Regra |
|---|---|
| Coifa × ombreiras (todos os níveis) | nada da coifa abaixo de z 1,640 nem a mais de 10 do capuz |
| Máscara (todas) × Cilício | a gola começa a 15 da descida do capuz; nuca até 5 de altura |
| Cilício × arma, com o braço levantado | sem placas, a folga cresce; a gola segue os pesos da mozeta |
| Mangas × terço e pena do tinteiro | começo a 22 do punho; pena a 30 ou mais |
| Barra × Botas, até as garras do nível 6 | a barra não cresce para dentro mais de 3; conferir no `run-loop` |
| Barra × escapulário e falanges | 30 de folga atrás; à frente ele acaba em z 0,439 |
| Vara × ombreiras | cabeça de raio 97 contra 178 permitidos |
| Barra × chão, no `death` | assenta com a saia; pode entrar até o que a manga entra hoje |

**Regra que evita quase todos os furos:** Coifa, gola e Barra são **a superfície do próprio pano, empurrada para fora**, com os mesmos pesos.
**Na versão leve elas têm de nascer do `corpo.glb` leve**, e não da redução da peça cheia: as duas malhas da saia são diferentes e uma
furaria a outra.

## 5. Triângulos e desenhos
| Peça | Cheia | Teto da cheia | Leve | Teto do leve | Textura leve |
|---|---|---|---|---|---|
| Vara de cinza | 8 000 | 14 000 | 2 400 | 3 950 | 512 |
| Coifa | 2 600 | 4 500 | 1 050 | 1 850 | 512 |
| Cilício, com coluna e cordas | 11 400 | 14 000 | 3 600 | 4 950 | 512 |
| Mangas de copista | 2 200 | 3 500 | 720 | 1 150 | 512 |
| Barra pesada | 3 080 | 3 500 | 956 | 1 050 | 512 |
| Sandálias | 1 200 | 4 500, com a bota | 420 | 850 | 256 |
| **Soma** | **28 480** | | **9 146** | 13 800 | |

- **Vestido inteiro, leve:** corpo 15 890 (tabela do `leve.py`) + 9 146 = **25 036**. Na pior mistura das duas famílias, os tetos dão 29 690: abaixo de 30 000.
- **Desenhos:** 7 (corpo e seis peças), um material cada. A oitava vaga fica livre.
- **O número a vigiar é a Barra leve:** depende de quantas faces a saia leve tem ali. Se passar de 1 050, os chumbos vão para a textura.
- No leve, os nós das cordas são 8 triângulos cada; costuras, pontos e alfinetes vão no relevo.

## 6. Superfícies, para Materiais
| Superfície | Cor | Rugosidade | Relevo e desgaste | De onde |
|---|---|---|---|---|
| `linho` | #CFC4A6 | 0,90 | trama de 1; vinco, encardido nas beiras | a tira de linho do cajado |
| `pelego` | #B3A585 | 0,95 | lã curta em tufos de 12 a 18, pó na beira de baixo | `texturas.la_feltrada`, mais solta |
| `crina` | #3A3028 | 0,70 | trama de 4, pelos soltos, brilho ao comprido | `texturas.pelo`, fio grosso |
| `freixo_cinza` | #A8A296 | 0,92 | veio aberto, cinza no alto, carvão no fundo #26221F | pintor `madeira` |
| `risco_aceso` | #3DFFC4 | 0,40 | emissão 3,0; borda de brasa preta | `luz_dele` |
| `corda` | #8F7F62 | 0,90 | três fios | pintor `corda` |
| `sola` | #8C7C60 | 0,85 | veio reto, gasto no calcanhar | pintor `madeira` |
| `pergaminho` | #C2AE84 | 0,82 | poros, dobra, tinta que não se lê | o do nível 4 |
| `tinta` | #1F1E24 | 0,60 | mancha de borda escura | pintura |
| `chumbo` | #7C7F82 | 0,62, metal 0,6 | selo gasto, sem figura legível | `metal_nobre`, fosco |
| `bronze` | #7D6238 | 0,60, metal 1 | igual ao do nível 1 | o de hoje |
| `osso_cru` | #B8A983 | 0,80 | igual ao do nível 1 | o de hoje |

## 7. Até o nível 3
A **forma fica** (vara, touca, gola, manga, barra, sandália). Muda o acabamento, como um livro que se faz, e o metal pequeno passa a ser o do nível.

| Nível | Leitura | Vara | Touca e gola | Manga, barra e pés |
|---|---|---|---|---|
| **1. Rascunho** | linho cru, pelego, crina, cinza; alfinete de bronze | folha rachada | touca lisa; crina rasgada | manchadas; lã à vista |
| **2. Pautado** | **pergaminho com linhas pretas de pauta**; pregos e fechos de ferro escuro | cintas de ferro fecham a racha em três janelas acesas; ponta de brasa | touca de pergaminho com pauta; gola com tábuas de capa nos ombros, baixas (até 14) | barra em folhas cosidas, com pauta larga; fecho de ferro; sola ferrada |
| **3. Encadernado** | **velino branco, traço preto cheio e fecho de latão** | as duas metades viram bico de pena com fio de latão; risco inteiro e direito | touca branca com fita preta; gola de crina trançada em lombada, com cinco nervos | barra branca com margem preta em toda a volta; fechos de latão |

- De cima, o degrau é **a quantidade de preto escrito no claro**: manchas, depois linhas, depois uma margem cheia. As letras nunca se leem.
- A luz não cresce: continua só na vara, até o nível 3. Os tetos de triângulos são os mesmos.
- Os 41 nós das costas ficam nos três níveis.

## 8. Para quem constrói
- **Nome do arquivo:** proponho `<encaixe>_t<nível>b.glb` (por exemplo `peito_t1b.glb`), como a variante `t4m`. O `b` é a família.
- **`builds.md`, 2.1,** diz que a família nova "usa o mesmo modelo da antiga": esta entrega muda isso.
- **Ordem:** Barra pesada, Cilício e Coifa primeiro (são o que se vê); depois Vara, Mangas e Sandálias.
- **Conferir:** as duas famílias lado a lado, a 64 px, em cinza; e uma peça de cada vez sobre o kit 1 completo.
- **Não incluir:** letra legível, cruz, sangue, bico ou espinho no cilício, franja longa, caveira, metal grande, brilho fora da vara.

## 9. Fontes e dúvidas
Só li resumos de busca (24/12/2026); as páginas não abrem daqui.

| O quê | Fonte |
|---|---|
| Cilício: pano áspero de pelo de cabra, em camisa ou cinto, por penitência; no fim da Idade Média também em forma de escapulário | [Enciclopédia Católica](https://www.newadvent.org/cathen/07113b.htm), [Wikipedia](https://www.wikipedia.org/wiki/Cilice) |
| Cassiano condenava usá-lo por fora, por vaidade | a mesma busca |
| Selos de chumbo do papa, de 36 a 39 de diâmetro e 5 a 6 de espessura | [Museu de Londres](https://www.londonmuseum.org.uk/collections/v/object-533037/lead-seal-impression-bulla/) |
| Pauta riscada a ponta seca e depois a chumbo | [Universidade de Nottingham](https://nottingham.ac.uk/manuscriptsandspecialcollections/researchguidance/medievalbooks/layingoutthetext.aspx) |

**Sem fonte, invenção minha:** manga de copista como resguardo, peso de chumbo em barra de hábito, a coifa por cima do capuz, os 41 nós, a carta no peito. Os selos
do design são do **bispo**; as medidas que achei são de selos do papa.
**Decidido pelo Diretor:** ele não foi expulso; ficou sozinho no mosteiro, como no `../roteiro.md`. A carta do peito é a do bispo.
Em 2026-12-24: a carta sai do Cilício comum. Vira peça solta (`carta.glb`, mesmas medidas) e só aparece na peça única Carta sem Resposta.
Cilício, coifa e arma seguem os nomes de `../../classes.md`.