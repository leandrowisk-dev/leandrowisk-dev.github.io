# Venâncio Cardo: Varinha e Grimório

Duas armas, duas formas cada uma (A e B), para a prancha de conceito. Para máquina: [`design-varinha-grimorio.json`](design-varinha-grimorio.json).
Convenções de `design-armas-novas.md`: frente = -Y, esquerda dele = +X, medidas em mm, posições no corpo em m. **Números de papel**, e os da Varinha são os da antiga, já trocada (`LEIA.md`, "Varinha").

> **Decidido em 2026-12-25 pelo dono do projeto: Varinha A, "Osso torcido", e Grimório B, "O livro proibido". Cada arma tem um visual só:** os seis níveis abaixo já não se fazem. As propostas ficam como registo.
>
> **Varinha trocada em 2026-12-30:** o usuário não gostou da "Osso torcido" (não parecia varinha nem se segurava como uma) e escolheu a "Osso fino", A de `conceitos/varinha_3.jpg`. É essa que está modelada; o que este documento diz da Varinha fica como registo da antiga. Medidas e encaixe: `LEIA.md`, "Varinha".

| | A | B | Escolha |
|---|---|---|---|
| **Varinha** | Osso torcido: dois ossos em espiral, abertos em volta de uma luz | Garra: osso inteiro, três garras a segurar um vidro aceso | **A** |
| **Grimório** | O livro da cintura, aberto na mão | O livro proibido, maior | **B** |

## 0. O que vale para as duas
- **Uma malha para os seis níveis.** Mudam as imagens de cor, metal e luz. "Efeito do jogo" = o jogo desenha, não está na malha.
- **Tela:** câmera de 42°, 11 mm por pixel. Entre parênteses, a prova dura de 64 px (17 mm por pixel).
- **Luz fraca nos níveis 1 a 4.** O pedido só traz luz do Gravado em diante. Proponho a luz dos mortos (#3DFFC4, força 1,2) já no 1, **só** no vidro da varinha e na dobra do livro: sem ela, parada, a varinha é um pau e o livro é só um livro. O 5 e o 6 acendem também a escrita.
- **Duas imagens de luz por arma:** uma para 1 a 4, outra para 5 e 6.
- **Escrita:** hastes de pena, como na Foice. Não é alfabeto nenhum. Sem estrela, círculo mágico, cruz, rosto ou olho.
- As cores são as do `../kits.json` e as já aprovadas para as armas novas.

---

## 1. Varinha
**Contorno: haste clara e curta que se abre numa cabeça vazada, com luz dentro.** Uma mão, a direita. z 0 = meio da pega; a haste sobe em +z.

**Como não vira outra coisa**
| Perigo | O que evita |
|---|---|
| Faca | nada chato, sem fio, sem guarda, ponta que não fura |
| Pau, flauta | a cabeça tem umas três vezes a largura da haste; nenhum furo na haste |
| Maça | a cabeça é vazada: vê-se a luz e o fundo entre as garras |
| Tocha | luz verde-água, contorno facetado, nunca em forma de gota ou chama |
| Cajado dele | sem caveira, sem vértebras, sem sino |

**Mudei a ideia B do pedido.** Uma haste com uma mãozinha de dedo esticado é a forma do *yad*, o ponteiro com que se lê a Torá. Na mão de um vilão, em 1350, seria uma ofensa, e a regra é não usar símbolo real. Também se lia mal: a mão fechada vira um caroço de 10 px.

**Por que é dele** (novo). É uma pena que escreve no ar: a luz é a tinta de cinza do tinteiro. Os ossos são de bicho, porque as relíquias dos irmãos ele não parte.

### Medidas comuns
| Parte | Medida |
|---|---|
| **Pega** | Ø 37, z -60 a +60, tira de couro |
| **Total** | cerca de 555; 452 a 456 acima do meio da pega, uns 400 livres acima da mão |
| **Osso** | `mixamorig:RightHand`, tudo rígido, sem osso novo |

### A. Osso torcido (escolhida)
Dois ossos de asa de grou, enrolados. Um é claro, o outro escuro: é isso que mostra a torção.

| z | 60 | 150 | 235 | 265 | 300 | **335** | 370 | 405 | 435 | 456 |
|---|---|---|---|---|---|---|---|---|---|---|
| Eixo de cada osso ao centro | 11 | 11 | 11 | 26 | 46 | **53** | 47 | 30 | 18 | 24 |
| Grossura do osso | 24 | 23 | 22 | 22 | 22 | **20** | 18 | 14 | 10 | 4 |

- **Voltas:** 1,25 na haste (z 60 a 235) e **uma inteira na cabeça** (z 235 a 440). Assim ela nunca fica de perfil.
- **Haste** Ø 44 a 46. **Cabeça** Ø 126. **Pomo:** as duas pontas nodosas, Ø 58, z -62 a -100.
- **Luz:** conta de vidro Ø 58, centro em z 335, sobre um espigão Ø 10. Vão de 14 até os ossos.
- **Bico:** as duas pontas viram um pouco para fora, como pena aberta. Tiro em (0, 0, 470).

### B. Garra (proposta, não escolhida)
Uma canela de boi inteira, com três garras de osso no alto, fechadas sobre um caco grosso de vidro da lâmpada da igreja, cheio de tinta acesa.

| Parte | Contorno (raio, z) |
|---|---|
| **Pomo**, a cabeça do osso | (0, -104) (19, -102) (30, -92) (30, -82) (26, -72) (18,5, -62) |
| **Haste** | (18,5, 60) (21, 76) (20, 140) (22, 200) (27, 245) |
| **Colar** | Ø 62, z 245 a 277, dois cordões |
| **Garra**, linha do meio | (27, 262) (50, 288) (64, 325) (**64, 365**) (54, 405) (38, 436) (27, **452**) |
| **Vidro**, seis faces desiguais | (24, 272) (35, 300) (**36, 370**) (28, 405) (12, 428), topo rombudo |

- **Três garras a 120°.** Largura de frente 26 na raiz, 22 no meio, 6 na ponta; grossura 20 a 5. Ponta virada para dentro, romba.
- **Cabeça** Ø 148 por fora; vista de lado, 116 a 131. **Vão de 18** entre garra e vidro: é o que a separa de uma maça.
- Tiro em (0, 0, 460); no osso da mão, (-0,034; 0,089; 0,472) m.

### Como se lê
Pose `idle_light-loop`: pega em (-0,40; -0,45; 1,09), haste apontada para (-0,20; -0,24; 0,95).

| Vista | Comprimento fora da mão | Cabeça A | Cabeça B | Luz A | Luz B, largura × altura |
|---|---|---|---|---|---|
| **De frente** | 21 px (14) | 9 a 11 (6 a 7) | 11 a 12 (7 a 8) | 5 (3) | 6 × 10 (4 × 6) |
| **De costas** | 32 (21) | igual | igual | igual | 6 × 13 (4 × 8) |
| **Lado esquerdo dele** | 32 (21) | igual | igual | igual | 6 × 13 (4 × 8) |
| **Lado direito dele** | 23 (15) | igual | igual | igual | 6 × 10 (4 × 6) |

- A haste tem 4 a 5 px (2 a 3). As garras tapam cerca de um terço da luz.
- Nas quatro vistas a varinha fica fora do corpo. **Pior diagonal,** câmera atrás e à esquerda dele: o corpo tapa a mão, e a cabeça acesa aparece por cima do capuz. Por isso não a encurtem.
- **No tiro (efeito do jogo):** clarão de 0,12 s na ponta e rasto fino. No 4º, clarão com o dobro do tamanho.

**Tinha proposto a B; o dono do projeto escolheu a A.** A B tem perto do dobro da luz da A, contorno mais pesado e aguenta os 64 px.
**O que não me convence:** na B, é a forma mais comum de varinha de jogo, e se a luz falhar aproxima-se de uma maça. Na A, a torção é o mais bonito e some a 64 px: cada osso fica com pouco mais de 1 px.

### Seis níveis
| Nível | B: haste | B: garras e colar | A: osso claro · osso escuro | Pega | Luz |
|---|---|---|---|---|---|
| 1 de Couro | osso cru #B8A983, 0,80, racha pintada com corda | garras de osso cru; colar de corda #B7A57C | #B8A983 · #6B4E30 | #B58E5E | #3DFFC4, 1,2, vidro baço |
| 2 de Ferro | osso #CBBE9C, 0,70 | **ferro** #4C5056, 0,48, quina #8A8E93 | #CBBE9C · ferro #4C5056 | #5A3B27 | igual |
| 3 de Aço | osso polido #E0D6BC, 0,45 | **aço** #D0D6DD, 0,20; colar de latão #C8A050 | aço #D0D6DD · sulco #3E4550 | #3A281D | igual |
| 4 Gravado | **preto** #343942, 0,36, trepadeira de ouro | **ouro** #D2A24C, 0,28 | ouro #D2A24C · #343942 | #17181C | igual |
| 5 Encantado | osso prateado #C9D2D4; faixa #12363A em espiral, com escrita acesa | prata #DDE5EA, 0,20 | prata #DDE5EA · esmalte #12363A com escrita | #2B3038 | **#3DFFC4, 3,0** |
| 6 do Abismo | osso negro #342E3B, rachas #9A4DFF pintadas, escrita acesa | metal preto #1E1A24, quina #7A6E8C | #7A6E8C · #1E1A24 com escrita | #1E1A24 | **#9A4DFF, 3,5** |

Faixa de escrita: 20 de largura, uma volta e meia entre z 80 e 235. Trepadeira: ramo de 8.

| O pedido diz | Aqui |
|---|---|
| Ferro: anel na base da ponta | o colar existe em todos; no 2 é ferro |
| Aço: ponta mais comprida | saiu do pedido |
| Aço: guarda pequena | **tirei:** guarda lê-se como punhal |
| Gravado: letras com luz fraca | trepadeira de ouro, como nas outras peças; a escrita acesa fica para o 5 e o 6 |
| Encantado: a ponta abre-se, uma lasca flutua | já é aberta em todos; a lasca é **efeito do jogo** |
| Abismo: três lascas a girar | **efeito do jogo**, até 90 do centro da cabeça |

**Triângulos** (dividem o teto da arma com o objeto da anca):
| | Pomo e haste | Pega | Colar | Cabeça | Luz | Cheia | Leve |
|---|---|---|---|---|---|---|---|
| A | 1 400 | 500 | não tem | 1 200 | 300 | **3 400** | **1 000** |
| B | 900 | 500 | 400 | 1 300 | 300 | **3 400** | **1 000** |

**Varinha de três pontas:** custo à parte, outra malha. As garras abrem para fora, até Ø 240, com um vidro pequeno em cada ponta: de cima, três luzes em triângulo.

---

## 2. Grimório
**Contorno: um retângulo claro, aberto, à frente do braço esquerdo.** Direita vazia, para o gesto.

### O livro de hoje, medido em `props.py`
| Parte | Medida |
|---|---|
| Fechado | **200 × 280 × 90** (largura, altura, espessura) |
| Tábuas; miolo | 15 cada; 60 de folhas, 268 de altura |
| Ferro | 4 cantoneiras de 48, duas tiras na lombada, fecho de 22 no meio |
| Outros | sinal da capa Ø 74, já aprovado; fita vermelha 20 × 190 |
| Onde | quadril esquerdo, centro perto de z 0,735, preso às argolas de +64° e +95° |

### Duas formas
Contorno de um lado, visto do pé do livro: (x, z), com z 0 na palma. O outro lado é espelho.

| | **A. O livro dos nomes** (proposta, não escolhida) | **B. O livro proibido** (escolhida) |
|---|---|---|
| Ideia | o da cintura, aberto ao meio | o *Liber Silentii*, do armário trancado; tamanho de livro de coro pequeno (novo) |
| Fechado | 200 × 280 × 90 | 240 × 340 × 100 |
| **Aberto** | **440 × 280**, 114 de alto | **533 × 340**, 110 de alto |
| Com friso e cantos | 456 × 296 | 549 × 356 |
| Lombada | arco de 90; dobras em (±36, 24) | arco de 100; dobras em (±40, 23) |
| Tábua, por baixo | (36, 24) a (219, 73), sobe 15° | (40, 23) a (266, 63), sobe 10° |
| **Página, por cima** | (0, 50) (12, 66) (35, 80) (80, 88) (140, 98) (212, 114) | (0, 52) (14, 70) (45, 84) (110, 90) (180, 99) (258, 110) |
| Folha | 183 × 268 | 222 × 326 |
| **Friso** nas três beiras de fora | 14 à vista, 8 para fora | 16 à vista, 8 para fora |
| **Cantos** | 4, pernas de 60, 12 para fora | 4, pernas de 76, 14 para fora |
| Fecho | uma lingueta de 22 × 40, solta | duas |
| Corrente | 3 elos soltos na cabeça da lombada, o último partido | 5 elos, igual |
| Fita vermelha | sim, cai 120 pelo pé | não tem |

**O friso é novo** e é o que mostra o nível: de cima, a capa quase não se vê.

**Página:** duas colunas de escrita por folha, 62 × 200 na A e 76 × 246 na B, com margem de 26 em volta. A tinta cobre no máximo um quarto da folha: de longe tem de continuar clara. A dobra do meio leva a linha de luz, 8 × 240 na A e 8 × 300 na B.

### Como se segura
| | A | B |
|---|---|---|
| **Punho esquerdo** | (0,35; -0,30; 1,05), **onde já está** no `idle_light-loop` | (0,385; -0,33; 1,06) |
| **Meio da palma** | (0,36; -0,38; 1,08) | (0,40; -0,42; 1,08) |
| Mão | palma para cima sob a lombada, dedos abertos, **polegar por cima do pé do livro, na dobra** | igual, com uma tira de couro de 40 nas costas da mão |
| Apoio | só a mão | mão, e o antebraço sob a metade de baixo |
| Altura das páginas | ~1,17, no alto da barriga | ~1,17 |
| Osso | `mixamorig:LeftHand`, rígido | igual |

- **Inclinação: 12° para ele.** A cabeça do livro fica mais alta que o pé e a lombada aponta para a frente. Rosto e páginas não se tapam.
- **Por que 12° e não mais:** cada grau que melhora as costas tira da frente. A 12°, a página mostra 0,81 da área de costas, 0,50 de frente e, de lado, 0,82 numa folha e 0,44 na outra.
- **B sem corrente ao ombro**, ao contrário do pedido: ela atravessaria ombreiras e mozeta quando o braço mexe e pediria ossos novos. A tira na mão faz o mesmo serviço.

| **Na cintura fica** | |
|---|---|
| **A** | só as duas argolas vazias do cinto. Livro, corrente e fita saem: é o segundo corpo, sem livro |
| **B** | tudo como hoje, livro pequeno incluído. São dois livros nele |

O tinteiro, o crânio e o terço ficam nos dois casos.

### Como se lê
| Vista | A, largura × altura | B | O que tapa |
|---|---|---|---|
| **De frente** | 40 × 13 px (26 × 8) | 48 × 15 (31 × 10) | nada |
| **De costas** | 40 × 21 (26 × 13) | 48 × 25 (31 × 16) | o ombro esquerdo; ficam à vista uns três quartos |
| **De cada lado** | 25 × 27 (16 × 17) | 30 × 32 (20 × 21) | da direita dele, um pouco do peito |

Os ombros têm uns 53 px. **Pior diagonal,** câmera atrás e à direita dele: o capuz tapa o meio e sobram dois cantos claros, menos de metade do livro. Aí ajudam a mão direita que aponta e o livro que sobe um palmo na `book_command`.

**Tinha proposto a A; o dono do projeto escolheu a B.** A A já é um retângulo de 40 px, é o objeto da história dele, não duplica livro e deixa livres uns 870 triângulos do corpo (número do pedido).
**O que não me convence na A:** pede um segundo corpo, e o livro da cintura não muda de nível quando ele usa outra arma. Se na prancha parecer pequeno, **aumentar a 1,15 na mão** (506 × 322) antes de passar à B.
**Na B:** tem perto de uma vez e meia a área, mas tapa a cintura e o terço, fica quase da largura dele e não se explica por que o livro dos nomes continua pendurado.

### Seis níveis
Servem para A e B.
| Nível | Folha | Margem de 26 | Friso e cantos | Capa, por fora | Luz |
|---|---|---|---|---|---|
| 1 de Couro | #C2AE84, beiras sujas #8F7F62 | nenhuma | couro gasto #7A5234, 0,75, costura de corda | couro gasto, fio atado pintado | dobra #3DFFC4, 1,2 |
| 2 de Ferro | #CBBE9C | uma linha #33363B de 6 | **ferro** #4C5056, 0,48, quina #8A8E93, rebites | #5A3B27, ferrugem junto ao ferro | igual |
| 3 de Aço | **#D8CDAE**, a mais clara | duas linhas #6A727D de 6 | **aço** #D0D6DD, 0,20; fecho de latão | #3A281D com placa de aço pintada | igual |
| 4 Gravado | #DACDA8 | **preta** #17181C com trepadeira de ouro | **ouro** #D2A24C, 0,28 | #343942 com trepadeira | igual |
| 5 Encantado | #C9D2D4 | esmalte #12363A, escrita acesa | prata #DDE5EA, 0,20 | #2B3038 com fio de prata | **dobra e escrita, #3DFFC4, 2,0** |
| 6 do Abismo | margem **clara** #B9ABD0, colunas pretas #1E1A24, letras acesas | faz parte da folha | metal preto #1E1A24, quina #7A6E8C | negra, rachas #9A4DFF pintadas | **dobra e escrita, #9A4DFF, 2,5** |

**No 6 não escureci a folha toda.** Preta sobre o hábito escuro, sumia. Assim são dois blocos negros numa moldura clara, e continua livro.

| O pedido diz | Aqui |
|---|---|
| Couro mole, capa dura, placa de aço | pintado: a malha é uma só |
| Lombada saliente | a mesma em todos; não se vê com o livro aberto |
| A página acende no golpe | **efeito do jogo**, um clarão por cima da folha, em todos os níveis |
| Gravado: letras acesas fracas nas margens | trepadeira de ouro, sem luz; a escrita acesa fica para o 5 e o 6 |
| Encantado: linhas de luz que sobem | **efeito do jogo** |
| Abismo: folhas soltas que não caem | **efeito do jogo**, 2 ou 3, até 250 acima da página |
| Abismo: fecho de dentes | custo à parte; tem 2 px, não aconselho |

**Triângulos:**
| | Tábuas e lombada | Páginas | Friso e cantos | Fecho | Corrente | Fita ou tira | Cheia | Leve |
|---|---|---|---|---|---|---|---|---|
| A | 1 000 | 900 | 1 400 | 300 | 400 | 100 | **4 100** | **1 270** |
| B | 1 100 | 1 000 | 1 500 | 500 | 600 | 200 | **4 900** | **1 510** |

**Grimório dos gritos:** o fecho em boca aberta não se vê de cima, e livro com boca na capa lembra um livro de filme muito conhecido. Proposta: um rasgão queimado no meio das duas folhas, escuro, com luz no fundo. Custo à parte; desenhar depois.

---

## 3. Para a prancha
Igual às da Foice: duas formas lado a lado e, depois, os seis níveis da proposta.
1. **Peça sozinha, de perto,** nível de Ferro. Varinha a prumo; livro aberto a três quartos e fechado ao lado.
2. **Na mão dele, a 42°:** frente, costas, os dois lados e a pior diagonal de cada arma. Pega curta para a varinha; para o livro, a pose da secção 2.
3. **No tamanho do jogo** e a 64 px. **Uma com a luz apagada:** a varinha tem de continuar varinha.
4. **Seis níveis,** com os efeitos do jogo em traço leve e a legenda "efeito do jogo".

**Reprovar e voltar a mim se:** a cabeça da Varinha B parecer maça fechada; a folha parecer cinza e não clara; os níveis 3 e 4 ficarem com diferença menor que 10 a 64 px.

## 4. Riscos, do pior para o menor
1. **Manga esquerda contra o livro.** A boca da manga cai por baixo da palma; deixar 12 livres e medir no `run_light-loop`.
2. **Mão direita no Grimório.** As `*_light` têm-na fechada numa pega: precisa de mão aberta, senão segura o ar.
3. **Varinha maior que a provada.** As folgas foram medidas com 400 acima da pega e Ø 60; aqui são 452 e Ø 148. Havia 259 até as ombreiras: deve sobrar, mas medir.
4. **Canto de dentro do livro contra a barriga:** uns 100 de folga, de papel; ver ao correr.

## 5. Decidir
> **O usuário escolheu a Varinha A, osso torcido, e o Grimório B, livro proibido, com um visual só cada um (2026-12-25).**
>
> **Diretor, 2026-12-25:** a escolha entre A e B é do usuário, na prancha. Aceites: luz fraca nos níveis 1 a 4, as histórias marcadas (novo) e as mudanças ao pedido.

1. Varinha A ou B; Grimório A ou B.
2. Luz fraca nos níveis 1 a 4. Sem ela, o vidro fica cor de osso e só acende no tiro.
3. Histórias marcadas (novo): ossos de bicho, vidro da lâmpada da igreja, *Liber Silentii* como livro B.

## 6. Fontes
Só li resumos de busca (25/12/2026); não abri páginas nem vi imagens.
| O quê | Fonte | O que ficou |
|---|---|---|
| *Yad*: haste com mãozinha de indicador esticado, muitas vezes de prata, também de osso | [Wikipedia](https://en.wikipedia.org/wiki/Yad), [Jewish Encyclopedia](https://www.jewishencyclopedia.com/articles/15047-yad.html), [V&A](https://collections.vam.ac.uk/item/O71109/yad-unknown/) | motivo para largar a ideia B do pedido |
| Luz presa em garras é tema corrente em cajados de fantasia | [Fab](https://www.fab.com/listings/753699d5-6a0c-48da-a125-da214ce8eea2) | só o tema; a forma é nossa |
| Livros de coro com ~59 × 42 cm fechados, cantos e bossas de metal; há menores, de 37 × 25 | [Met](https://www.metmuseum.org/art/collection/search/471898), [Les Enluminures](https://www.textmanuscripts.com/tm-assets/tm-descriptions/descriptions-spring26/TM%201348%20Franciscan%20Antiphonal%20Missarum%20KK%20SH%20FINAL.pdf) | tamanho da B, pelos menores |
| Patins medievais de osso, 245 a 270 mm | [London Museum](https://londonmuseum.org.uk/collections/v/object-32898/ice-skate) | osso inteiro como peça; o nosso tem uns 350, exagerado para se ler |

**Sem fonte:** varinha de osso medieval, vidro com tinta, ossos torcidos. São invenção.

## Log
- 2026-12-25 — Designer: primeira versão, duas formas por arma, para a prancha de conceito.
