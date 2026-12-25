# Venâncio Cardo: segunda família de peças (linha Do Claustro)

Seis peças que trocam nos mesmos encaixes da primeira família (`../kits.md`) e se misturam com ela, uma a uma. Corpo, hábito, capuz,
mozeta, saia, livro e ações não mudam. Para máquina: [`design-familia-2.json`](design-familia-2.json).
As secções 1 a 6 descrevem o nível 1; a 7, os níveis 2 a 6, que só trocam duas imagens.
Convenções do `../kits.md`: frente = -Y, esquerda dele = +X, medidas em mm, alturas em m; na arma, z a partir da ponteira.
**Números de papel:** os desta página são os do desenho; os medidos no modelo estão no `LEIA.md` e no `../modelo.md`. Tela a 52°, 17 mm por pixel.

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

## 7. Níveis 2 a 6: só duas imagens
Malha, UV e relevo são os do nível 1. Trocam-se **a imagem de cor** e a de **rugosidade e metal**. O que está em relevo (trama, tufos, costuras, pontos, selos, nós) não muda
de lugar: muda de cor, ou vira fio de metal. O nível 1 fica como está aprovado.

### A ideia, de 1 a 6
| Nível | O livro | De cima, a 64 px | O mesmo nível na família 1 |
|---|---|---|---|
| **1. Rascunho** | pano cru | creme, gola preta | couro castanho |
| **2. Pautado** | o pano toma banho de tinta de ferro e **fica cinza**; riscam-se as pautas | **cinza com listras pretas** | ferro escuro e couro |
| **3. Encadernado** | velino e margem | **branco com um anel preto** e fio de latão | aço claro, sem preto |
| **4. Iluminado** | folha de ouro | **ouro com um anel preto** | escuro com fio de ouro: **o contrário** |
| **5. Encantado** | escreve-se sozinho | **verde-negro com beiras de prata e uma linha verde-água** | prata com faixa escura: **o contrário** |
| **6. Do Abismo** | ardeu, e a letra ficou | **cinza de cinzas, anel de carvão e a mesma linha em violeta** | preto rachado: **o contrário** |

**A regra que separa as duas famílias:** nos níveis 4 a 6 o que é fundo numa é traço na outra. Usam as mesmas cores e nunca se confundem.
**Em cinza** (luminância do fundo): 0,56; 0,38 listrado; 0,75; 0,40 com brilho; 0,03 com beira clara; 0,36 com anel preto.

### Quatro zonas, iguais em todas as peças
| Zona | O que é |
|---|---|
| **Fundo** | o resto da peça |
| **Margem** | a faixa preta junto da beira |
| **Beira** | o relevo que já lá está: dobra da touca, boca da manga, ponto da barra |
| **Linha** | uma linha de escrita, **no mesmo lugar no 5 e no 6** |

| Nível | Fundo | Margem | Beira | Metal miúdo (selos, nós, alfinetes, tachas) | Risco |
|---|---|---|---|---|---|
| 2 | #A9A69C, rug. 0,90; encardido #7C7A72 | não há | #4C5056, **metal 1**, 0,48; quina #8A8E93 | #4C5056, metal 1, 0,48 | **pautas** #1F1E24, 0,70 |
| 3 | #E6E0D0, 0,62; vinco #BFB59C | #1F1E24, 0,55 | latão #C8A050, metal 1, 0,28 | latão; aço #D0D6DD, 0,16, nos alfinetes | filete de latão |
| 4 | ouro #D2A24C, metal 1, 0,42; vale #6B4A1E | #17181C, 0,50 | ouro, 0,28 | aço escurecido #343942, metal 1, 0,36, com aro de ouro | trepadeira #2E211C, 0,60, metal 0 |
| 5 | esmalte #12363A, metal 0, 0,30; vale #0A2023 | a mesma cor do fundo | prata #DDE5EA, metal 1, 0,22 | prata | **escrita** #3DFFC4, 0,60; à volta, 5 de #1F6B58 |
| 6 | cinza #A79FAE, 0,96; flocos #C9C3CE e #6E6776 | carvão #1E1A24, metal 0, 0,85 | metal preto #1E1A24, metal 1, 0,34; quina #7A6E8C | metal preto, com racha #9A4DFF | **escrita** #9A4DFF; miolo do traço #E0C4FF, 2 |

- **Metal sobre pano é fio de metal tecido:** ouro e prata seguem a trama que já existe. Se a cena os escurecer, baixar o metal do **fundo** 4 para 0,6; não clarear a cor.
- **Escrita:** traços de pena de 5, em grupos de 3 a 7, linha de 22 de altura. Lê-se como escrita e não é letra nenhuma. Não usar cruz nem ponto dentro de círculo.
- **Trepadeira:** ramo de 8, folhas de 14 a 20, um terço do fundo coberto.
- **Margem do 6:** a borda para a cinza é comida, com dentes de 4 a 15. As outras são direitas.
- **Sujidade:** no 2, a do nível 1 a 60%; no 3, só nas dobras, a 25%; no 4 e no 5, nenhuma, só a sombra; no 6, a fuligem.

### Por peça (larguras em mm)
**Coifa.** Beira = a dobra de 12. Costuras = as três, com 10 de largo.
| Nível | O que se pinta |
|---|---|
| 2 | **quatro pautas de 16**, de orelha a orelha, a cada 56; ponto das costuras #1F1E24. Boca e nó no cinza do fundo |
| 3 | margem de **26** (dos 12 aos 38 da beira); filete de latão de 4 aos 44; costuras no branco, com ponto preto. Boca **preta** |
| 4 | margem de 26; trepadeira nos quatro gomos, da nuca para a testa; nó e pontas de ouro. Boca #17181C |
| 5 | **as três costuras em prata, 10**; escrita dos 16 aos 38 da beira, em toda a volta; nó e pontas em prata. Boca #12363A |
| 6 | margem de carvão dos 12 aos 52, a escrita dentro dela no lugar da do 5; o alto em cinza; costuras #6E6776. Boca #1E1A24 |

**Cilício, com mais do que os outros.** A gola tem três faixas: **de fora** (30 a partir da beira de baixo), **do meio**, e **de dentro** (14 junto do capuz). A crina passa a ser tecida com fio do nível.
| Nível | Gola | Franja | Cordas e 41 nós | Coluna |
|---|---|---|---|---|
| 1 | crina preta | preta | corda clara | osso cru |
| 2 | meio em crina #2A2724; **dois anéis de arame de ferro de 20**, #8A8E93, metal 1, 0,48: um na beira de baixo, outro 28 mais para dentro | preta | corda #A79F8C; **nós de ferro** | #CBBE9C, vales com ferrugem #6B4630 |
| 3 | **faixa de fora e franja em crina branca** #E6E0D0, 0,70; filete de latão de 6; meio preto #1F1E24 | branca | corda branca; **nós de latão** | #E0D6BC, 0,45 |
| 4 | **meio em fio de ouro** com trepadeira escura; faixa de fora preta | preta, pontas de ouro de 6 | corda preta; **nós de ouro** | #DACDA8, quinas de ouro de 3 |
| 5 | meio de esmalte; faixas de fora (16) e de dentro (14) em **prata**; **escrita acesa** de 22, centro a 34 da beira | prata #C9D2D4 | corda de prata; **nós #3DFFC4** | #C9D2D4, 0,40; vales #1F6B58 |
| 6 | meio em **cinza**; carvão dos 0 aos 56 da beira, com a escrita violeta no lugar da do 5; cinco rachas de 4 a subir dali para o capuz | cinza, pontas #C9C3CE | corda de carvão; **nós #9A4DFF** | #342E3B, **quinas #7A6E8C de 4**, vales violeta |

Assim muda de anel todas as vezes: preto; preto com dois riscos; preto com orla branca; ouro; prata com linha acesa; cinza com carvão. **Nas costas**, os nós são duas fiadas de 41
contas da cor do nível. Atilhos e nó da frente: na cor das cordas.

**Mangas.** Medidas a partir do punho. Beira = 12 em cada boca. A janela e a veia não mudam.
| Nível | O que se pinta |
|---|---|
| 2 | **três pautas de 16** em volta, a 62, 110 e 158; a mancha de tinta da boca direita fica |
| 3 | margem preta de 22 a 62, no lugar da mancha, de corte direito; filete de latão de 4 a 68 |
| 4 | a mesma margem; trepadeira daí para cima |
| 5 | escrita de 40 a 62; o resto esmalte; beiras de prata |
| 6 | carvão de 22 a 78, com a mesma escrita; o resto cinza |

Esquerda: igual. As três provas de pena passam a ser #1F1E24 até o 4 e a cor da escrita no 5 e no 6. Atilhos: preto, latão, ouro, prata, metal preto. O 2 fica com alfinete de ferro.

**Barra pesada.** Medidas a partir da borda de cima. A lã é tingida: a cor de fundo vai nas pontas dos tufos, a do vale na raiz. Os 14 selos estão a 110, com 36.
| Nível | O que se pinta | Selos | Ponto grande |
|---|---|---|---|
| 2 | **duas pautas de 20**, a 35 e a 140; terra só nos últimos 40 | ferro | #1F1E24 |
| 3 | **faixa preta de 92 a 128**: branco, preto, branco | latão a brilhar no preto | latão |
| 4 | a mesma faixa; lã dourada, metal 0,6 e 0,50 na ponta, raiz #6B4A1E | aço escuro com aro de ouro de 4 | ouro |
| 5 | esmalte; **pontas de prata nos 25 de cima e nos 30 de baixo**; escrita entre selo e selo, de 99 a 121 | prata | prata |
| 6 | cinza; carvão de 82 a 138, com a mesma escrita; os 25 de baixo queimados | metal preto, racha violeta de 3 | metal preto |

O avesso acompanha o fundo a 40% de brilho. Cordões dos selos: na cor do ponto grande.

**Sandálias.** Pequenas: três coisas e chega.
| Nível | Sola | Beira da sola, 8 | Correias e tacha |
|---|---|---|---|
| 2 | #77736A, 0,85 | ferro | #1F1E24; ferro |
| 3 | #D8D0BC, 0,70 | #1F1E24 | brancas; latão |
| 4 | #2E211C, 0,60 | ouro | ouro, metal 0,6; ouro |
| 5 | #2B3038, 0,70 | prata | #C9D2D4; prata |
| 6 | #A79FAE, 0,96 | metal preto | carvão; metal preto |

**Vara de cinza** (à espera; vale quando for retomada). O sino leva o metal do nível.
| Nível | Madeira | Corda, linho e pano do sino | Risco |
|---|---|---|---|
| 1 | freixo de cinza | crus | #3DFFC4, 3,0 |
| 2 | #8F8B82; **anéis de pauta de 16**, a cada 60, de z 200 a 1000 | corda preta; linho cinza | igual |
| 3 | #DCD5C4, 0,55, polida; beiço da racha preto, 12 | corda preta; linho branco | igual |
| 4 | #CBBE9C com **uma fita de ouro de 16 em espiral**, passo 120; a cabeça toda de ouro | corda de ouro; linho #CBBE9C | igual |
| 5 | #2B3038; cabeça de prata | prata; linho esmalte | #3DFFC4, **4,0** |
| 6 | cinza #A79FAE; carvão de 14 à volta da racha e no último palmo da cabeça | carvão; linho cinza | **#9A4DFF, 3,5** |

### Luz
- **Vara:** já tem imagem de luz. **Gravá-la em tons de cinza**, branca no miolo, e pôr a cor na emissão do material. A imagem verde multiplicada por violeta sairia rosa no miolo e fraca no resto.
- **Coifa, mangas, barra e sandálias não acendem.** A escrita é só tinta muito clara e saturada. Dar emissão a estas peças sem uma imagem acenderia a peça toda.
- **Uma terceira imagem, só no Cilício:** a escrita e os 41 nós, em cinza, a 512 na cheia e 256 na leve. **Serve aos dois níveis**, porque a linha está no mesmo lugar: 5 com #3DFFC4 a 2,0; 6 com #9A4DFF a 2,5.
  Vale a pena por ser a peça mais escondida e estar no meio do boneco. Sem ela a peça continua a ler-se: é melhoria, não condição.
- A emissão do 5 pode respirar em 4 s e a do 6 bater em 1,2 s, como na família 1.

### Antes de gravar os seis
1. **Primeiro o Cilício 3 e 4 e a Barra 3**, numa tira ao lado do nível 1 e da família 1, a 52° e 64 px, a cores e em cinza.
2. Pautas de menos de 16, ou com passo menor que 48, **desfazem-se em cinza** a 64 px: não as fazer mais finas.
3. A sombra das dobras que hoje vai pintada na cor continua em todos os níveis. Sem ela o ouro e o esmalte ficam chapados.
4. Na leve, nenhum traço abaixo de 5, e os filetes de 4 sobem para 6.
5. **Mais arriscado:** ouro sobre lã, que pode parecer palha. Saída: raiz mais escura e só as pontas em metal. Depois, a cinza do 6 contra a mozeta clara: é o anel de carvão que a separa.

## 8. Para quem constrói
- **Nome do arquivo:** proponho `<encaixe>_t<nível>b.glb` (por exemplo `peito_t1b.glb`), como a variante `t4m`. O `b` é a família.
- **`builds.md`, 2.1,** diz que a família nova "usa o mesmo modelo da antiga": esta entrega muda isso.
- **Ordem:** Barra pesada, Cilício e Coifa primeiro (são o que se vê); depois Vara, Mangas e Sandálias.
- **Conferir:** as duas famílias lado a lado, a 64 px, em cinza; e uma peça de cada vez sobre o kit 1 completo.
- **Não incluir:** letra legível, cruz, sangue, bico ou espinho no cilício, franja longa, caveira, metal grande, brilho fora da vara (no nível 1; os outros seguem a secção 7).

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

**Sem fonte:** pano escurecido com tinta de ferro e velo dourado são invenção plausível.

## Log
- 2026-12-24 — Designer: seção 7 reescrita para os níveis 2 a 6. Saem as mudanças de forma dos níveis 2 e 3 (cintas de ferro, tábuas nos ombros, bico de pena, gola trançada): um modelo só
  por peça, e cada nível troca duas imagens. Terceira imagem proposta só no Cilício, comum ao 5 e ao 6.
- 2026-12-24: Diretor aprovou os níveis 2 a 6. A imagem de luz do Cilício entra (uma, em cinza, a mesma no 5 e no 6). Se o ouro da Barra parecer palha, raiz escura e metal só nas pontas.
