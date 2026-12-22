# Venâncio Cardo: o cajado, refeito

Pedido: refazer o cajado com referências. O antigo era uma vara reta com um crânio amarrado no topo:
silhueta de pirulito, que serve para qualquer necromante.
**Escolhido: o Báculo da Espinha** (opção A), a arma do **estado atual** (nível 0). As pesquisas estão em `referencias.md`,
seção "Cajado".

**Medidas.** Tudo em mm. **z** = altura a partir da ponteira, no chão. **x** = para o lado, + é a
esquerda dele (o lado do corpo). **y** = profundidade, **frente é -y**, como no resto do projeto. O
eixo (0, 0) é o eixo da pega. No `props.py` a origem é a pega: `z local = z - 1156`.

## 1. O que as referências ensinam

| Lição | De onde vem | O que vira aqui |
|---|---|---|
| Cada tipo de arma se reconhece pelo contorno; o enfeite vem depois | palestra de arte do Diablo III | um contorno por nível, e nenhum repetido |
| Forma grande lê melhor que muita forma pequena | relatório de arte do Diablo IV | 11 vértebras grandes, e não 40 ossinhos |
| Uma espinha comprida era bonita no papel e no jogo não parecia osso | painel do Necromante do Diablo III | cada vértebra tem vão, cintura e espinho; o crânio garante a leitura |
| No báculo do séc. XIII a curva **nasce de um colar**, tem **dentes na borda de fora** e **abriga uma figura** | Fitzwilliam, British Museum, Met | a espinha nasce da virola, os espinhos são os dentes, a figura é o abade |
| Existe báculo de **osso**, com a curva saindo da boca de um bicho | Met | osso num báculo é coisa da época |
| O abade levava um pano amarrado no báculo, onde a mão pega | *sudarium* | tira de linho acima da pega |
| Sino de mão, de ferro e madeira, tocado nos enterros | Londres, V&A, "dead bell" | o sino fica, num gancho de verdade |
| Madeira seca e viva, sem pedra preciosa | cajado de muda seca, Elden Ring | haste torta, com nós |

**Regras de leitura para a câmera do jogo** (1 px = 12 mm com a figura a 150 px):
1. **Cabeça larga.** De 6 a 8 vezes a haste. A antiga tinha 3,5 vezes (142 por 41) e lia com 12 px.
2. **Cabeça alta.** Uns 16% do comprimento. A antiga tinha 10%.
3. **A cabeça cresce da haste.** A cor e a grossura passam de uma para a outra, com um colar no meio.
4. **Um vazio grande** dentro da cabeça, de 40 mm ou mais. É ele que mata o pirulito.
5. **Um lado diferente do outro.**
6. **Três valores:** madeira escura, ferro com brilho, osso claro. O claro só na cabeça.
7. **Luz em poucos pontos e perto do claro.** Dois olhos e um ponto. Nada de contorno aceso.

## 2. As três opções

### A. Báculo da Espinha (escolhida)
Um báculo de abade em que a curva é uma **coluna de vértebras**. Ela brota da madeira, sobe por
fora, passa por cima do crânio do Abade Ourique e termina na frente dele, na menor vértebra, a do
noviço Tomé. O crânio fica **dentro** da curva, como as figuras dos báculos antigos, com a mandíbula
atada. O sino pende de um gancho de ferro.
- **Contorno:** um "C" de espinhos com o crânio no meio e um vazio em meia-lua entre os dois.
- **A favor:** só pode ser dele. Curva-se como ele se curva sobre a estante.
- **Contra:** o roteiro proíbe gancho de pastor. A seção 4 diz como não virar um.

### B. Raiz da Cova
A raiz de um teixo de cemitério, arrancada com o que tinha crescido em volta: 4 raízes torcidas e
desiguais sobem até z 2140, 2050, 1980 e 1900 e engolem metade do crânio. Seção de 34 na base a 12 na
ponta, abertura total de 300. A luz sai das frestas da madeira. O sino fica preso numa raiz.
- **Contorno:** galhada torta.
- **A favor:** a mais orgânica, e a cabeça nasce mesmo da haste.
- **Contra:** quase toda escura, some no chão da masmorra; e lê como druida.

### C. Sineira dos Quarenta e Um
Sem crânio. Dois fêmures de 330 abrem em "A" e seguram uma travessa de ferro com um **sino grande**
(Ø 170 × 190), aceso por dentro. O osso `sec_campainha_1` leva o **badalo arrancado**, com a chave do
armário do livro proibido.
- **Contorno:** um campanário pequeno.
- **A favor:** ninguém mais tem. Fala do sino e da igreja vazia.
- **Contra:** lê como sineiro ou padre; o roteiro põe o crânio do abade no cajado; e o sino tapa o vazio.

### Por que a A
1. **É a única que junta os cinco motivos dele** sem empilhar enfeite:
   - abade: a forma do báculo e o crânio;
   - 41 irmãos: vértebras em ordem e 41 talhos na haste;
   - coveiro: a ponteira é a sapata da pá;
   - escrivão: talhos em dezenas, como quem conta linhas;
   - sino: no gancho de ferro.
2. **Lê como necromante** (osso e crânio) **e como abade** (curva).
3. **Continua as costas dele:** a coluna do escapulário reaparece no cajado, e a escada de níveis já
   conta a história pela coluna.
4. **É construível:** as vértebras repetem um campo só, com 11 tamanhos.

## 3. Medidas da escolhida

### 3.1 Haste (madeira, `tinta_preta__madeira`)
Freixo torto, escurecido a fogo, 12 lados. A curva passa por estes pontos, com spline lisa:

| z | centro x | centro y | Ø | O que há |
|---|---|---|---|---|
| 66 | 0 | 0 | 44 | sai da ponteira |
| 200 | -10 | +4 | 40 | |
| 330 | -20 | +8 | 54 | **nó 1**, inchado para fora (-x), 60 de altura |
| 480 | -27 | +10 | 38 | |
| 620 | -28 | +10 | 38 | ponto mais torto |
| 760 | -20 | +7 | 52 | **nó 2**, para o lado do corpo (+x) |
| 900 | -8 | +3 | 38 | |
| 1020 | 0 | 0 | 37 | |
| **1066 a 1246** | **0** | **0** | **37** | **pega, reta** |
| 1340 | -10 | +8 | 40 | |
| 1400 | -14 | +10 | 54 | **nó 3**, com toco de galho cortado: Ø 24, 30 de comprimento, para fora e para trás |
| 1480 | -12 | +8 | 40 | |
| 1560 | -4 | +3 | 40 | |
| **1600 a 1795** | **0** | **0** | **40** | reta: aqui passa o sino. Nunca mais que Ø 41 |

- **Veio torcido:** 4 sulcos largos (9 de largura, 2 de fundo) dão uma volta a cada 500. Somem na pega.
- **41 talhos**, um por irmão, na face da frente, de z 1040 para baixo: 4 grupos de 10 (passo 9) e um
  sozinho no fim, em z 560. Cada talho tem 22 × 3 × 2, na textura. Entre os grupos, um **anel cavado na
  malha** (12 de altura, 3 de fundo): são 4 anéis, e só eles leem de longe.
- **Pega:** madeira a Ø 31 e couro gasto por cima até **Ø 37**. Um cordão boleado de Ø 43 e 8 de altura
  em cada ponta, em z 1062 e 1250. Couro mais liso e claro no meio (`couro`).
- **Linho do abade:** 5 voltas de tira de 26, z 1500 a 1580, Ø 46. Duas pontas coladas na haste, na
  frente: até z 1370 e 1415. Rígidas, sem osso (`cinza_mortalha`).

### 3.2 Ponteira (ferro)
A sapata da pá com que ele cavou as covas, dobrada em volta da madeira. Base plana de 44 × 30 em z 0;
corpo de 62 (x) × 40 (y) entre z 25 e 70; duas aletas de 16 × 4 que sobem pelos lados até z 120, com um
cravo Ø 9 em cada. Metal limpo só no fio de baixo.

### 3.3 Virola e gancho do sino (ferro)
- **Virola:** anel de z 1795 a 1835, Ø 52, com dois lábios de Ø 56 e 7 de altura, e 4 cravos Ø 9. É o
  colar de onde a curva nasce.
- **Gancho:** barra de 12 × 12 que passa por (0, -24, 1806), (0, -48, 1821), (0, -66, 1824) e
  (0, -74, 1814), com a ponta boleada.
- **Sino:** malha de hoje, sem mudança. Ponto de suspensão em **(0, -72, 1790)**. Sai o arame que ia ao
  queixo: agora a argola passa no gancho. O osso `sec_campainha_1` não muda.

### 3.4 Raiz que segura o crânio (madeira)
Acima da virola a madeira se divide em duas:
- **Pescoço:** (0, 0, 1800), (16, 6, 1850), (34, 12, 1900), (37, 9, 1933). Ø 34 na base e 26 no topo.
  Entra pelo furo da base do crânio, por trás da mandíbula.
- **Bainha da espinha:** sobe para fora e abraça as vértebras 1 e 2 com 4 dedos de raiz de 14 de
  largura, que afinam até 8 e somem no osso. **É esta passagem que faz a cabeça nascer da haste.**
- **Duas raízes agarram o crânio**, encostadas no osso (ajustar por raio, como as tiras de hoje). Nas
  coordenadas do crânio em escala 1:
  - do lado de fora, Ø 14 a 9: (-30, 60, -45), (-58, 45, -5), (-66, 10, 45), (-40, -30, 85), (-20, -55, 80);
  - do lado do corpo, Ø 12 a 8: (30, 60, -45), (60, 40, -10), (70, 20, 20).

  Nenhuma passa na frente das órbitas.

### 3.5 A curva de vértebras (osso)
A curva fica num **plano só**, girado para ler de frente, de lado e de costas. Nesse plano, **u** aponta
para o corpo e para a frente. Para passar a x e y: `x = 0,82·u` e `y = -0,57·u`. A largura da vértebra
fica na perpendicular do plano (`v`: x +0,57, y +0,82).

**Linha do centro (u, z):** (-14, 1800), (-52, 1842), (-88, 1895), (-109, 1958), (-101, 2025),
(-66, 2080), (-14, 2109), (46, 2108), (100, 2084), (134, 2045), (142, 2012). Comprimento de 584.

| # | centro u, z | centro x, y | comprimento | largura | fundura | espinho para fora | ponta a ponta |
|---|---|---|---|---|---|---|---|
| 1 | -36, 1824 | -30, +21 | 66 | 46 | 36 | 14 | 70 |
| 2 | -75, 1876 | -62, +43 | 64 | 44 | 35 | 30 | 78 |
| 3 | -101, 1933 | -83, +58 | 62 | 42 | 34 | 34 | 76 |
| 4 | -105, 1993 | -86, +60 | 60 | 40 | 33 | 34 | 72 |
| 5 | -87, 2047 | -71, +50 | 57 | 38 | 31 | 32 | 66 |
| 6 | -52, 2088 | -43, +30 | 54 | 36 | 29 | 26 | 60 |
| 7 | -5, 2109 | -4, +3 | 51 | 33 | 27 | 20 | 54 |
| 8 | 45, 2108 | 37, -26 | 48 | 30 | 25 | 20 | 48 |
| 9 | 87, 2090 | 71, -50 | 45 | 27 | 23 | 18 | 42 |
| 10 | 119, 2062 | 98, -68 | 41 | 24 | 21 | 15 | 36 |
| 11 | 138, 2030 | 113, -79 | 36 | anel Ø 30 | 12 | não tem | não tem |

- **Forma de cada uma** (1 a 10):
  - corpo de carretel: a cintura tem 78% da largura das pontas;
  - **espinho** em lâmina, para fora da curva: 14 de largura, 10 de espessura, ponta redonda, caído 30°
    na direção do começo da curva. "Para fora" é a direção que sai do ponto (u 20, z 1985);
  - dois processos dos lados, Ø 12, caídos 20° do mesmo jeito;
  - soldas largas entre as partes, de 5 a 7.
- **O comprimento já inclui o vão de 6** entre uma e outra. Por dentro corre um tutano escuro de Ø 14
  (`tinta_preta`), que junta tudo e escurece o vão.
- **A 11 é um anel:** Ø 30 por fora, furo de Ø 16, face virada para `v`. É a vértebra do Tomé, o último a
  morrer. O furo leva uma lente acesa (`espectral`).
- **Cor:** a vértebra 1 é quase da cor da madeira (detalhe 0,50) e vai clareando até a 5 (0,85). Da 6 à
  11 fica em 0,90. O crânio é o mais claro de todos (1,0).

### 3.6 O crânio do abade
- Malha de hoje em **escala 0,92**, com a origem em **(30, -18, 1966)** e a face para a frente (-y).
- **Rosto erguido 14°**, e a cabeça **tombada 8° para o lado do corpo**: ele escuta os nomes. Antes o
  queixo descia 12°, e na câmera do jogo (~33° de cima) a arcada escondia as órbitas acesas.
- O pescoço de madeira entra no furo da base logo atrás da mandíbula e acaba em (30, 2, 1930).
- **Boca fechada**, com a mandíbula 8 mais acima. Uma **tira de couro de 22 × 3** passa sob o queixo,
  sobe pelas têmporas atrás das órbitas e fecha no alto. O caminho é o das tiras de hoje, começando em
  (0, -45, -118). Foi Venâncio quem atou: ele tem medo do que o abade diria. **No nível 6 a tira arrebenta.**
- Fica todo fora da curva: 36 livres por cima, uns 50 para trás e 30 até o anel do Tomé.

### 3.7 Luz (#3DFFC4, `espectral`)
| Ponto | Tamanho | Força |
|---|---|---|
| 2 órbitas | lente de Ø 22 no fundo de cada uma (hoje 20 × 18), recuada para a borda ficar escura | a de hoje |
| anel do Tomé | lente de Ø 15 | metade das órbitas |

Só isso. São três pontos em triângulo, com o osso claro em volta. Haste acesa fica para os níveis 5 e 6.

### 3.8 Limites conferidos no papel
| Limite | Valor pedido | No desenho |
|---|---|---|
| Topo | até z 2150 | 2142, no espinho da vértebra 7 |
| Raio da cabeça | até 175 | 158, no espinho da vértebra 4 |
| Largura vista de frente | | cerca de 250, ou 21 px (era 12) |
| Haste entre z 1620 e 1790 | não engrossa | Ø 40, reta |
| Vão de dentro da curva | 40 ou mais | 36 a 70, do alto para o lado |
| Sino × queixo | sem tocar | 58 entre gancho e crânio, na malha |

São contas sobre a tabela, sem modelo. Na malha, o ponto mais justo do crânio é a vértebra: 18 de folga.

### 3.9 Triângulos
| Haste, talhos e pega | Ponteira | Linho | Virola e gancho | Raízes | 11 vértebras | Crânio com dentes | Tira e luz | Sino | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 200 | 150 | 180 | 330 | 420 | 1 570 | 1 820 | 230 | 864 | **6 764** |

Se passar de 7 000, corte primeiro nos processos dos lados das vértebras 7 a 10.

## 4. Como não virar gancho de pastor
O gancho de pastor é liso, vazio e da grossura da haste. Este tem espinhos por fora, crânio dentro,
osso no lugar da madeira e a ponta fechada sobre a testa.

**Teste obrigatório:** cabeça em preto chapado, com a figura a 150 px, de frente, de costas e dos dois
lados. Precisa aparecer:
- o crânio separado da curva por um vazio, de frente e de costas;
- pelo menos 5 espinhos;
- o sino solto da haste.

Visto bem de lado a curva se fecha e sobra o crânio com a crista por cima. É o ângulo mais fraco.

Se ainda parecer gancho, feche a ponta: a vértebra 11 desce para z 2005 e a 10 para z 2045. Se nem
assim, volte ao Designer antes de texturizar.

## 5. A família: uma arma por nível
O **Báculo da Espinha** é a arma do estado atual (nível 0). Os 6 níveis têm outras armas, no material do nível.
Cores e triângulos estão no `kits.json`. Só a arma tem nome próprio.

A **haste torta** serve do nível 1 ao 5, só com outra pintura. O **gancho do sino** e o ponto do sino são
iguais em todas. O crânio usa sempre a escala 0,92 e **ergue o rosto** (a câmera do jogo
vem de cima, uns 33°, e a sobrancelha esconde os olhos acesos do crânio reto): 14° no nível 0, 15° nos níveis 3, 4 e 6 e 10° no 5. Limites: topo até z 2150, raio da cabeça até 178.

| Nível | Material | Arma | Contorno em uma palavra | Motivo que as peças repetem |
|---|---|---|---|---|
| 1 de Couro | couro gasto, bronze fosco | Pá de Coveiro | **placa** quebrada | rachadura costurada com corda |
| 2 de Ferro | ferro martelado, rebites | Tenebrário de Finados | **escada** de velas | vela apagada, cera escorrida |
| 3 de Aço | aço polido, friso de latão | Duas Penas | **V** de penas | pena de aço com fenda |
| 4 Gravado | arabesco dourado | Báculo do Abade | **T** com duas volutas | trepadeira e janela de quatro lobos |
| 5 Encantado | prata, runas, cristais acesos | Lanterna dos Mortos | **torre** acesa | vela de cristal em arco ogival |
| 6 do Abismo | metal preto rachado de violeta | Voz do Abismo | **garra** aberta para cima | costela em garra |

### 1. Pá de Coveiro
- Madeira crua, ponteira só de madeira gasta. Pega de couro gasto. Sem linho e sem talhos.
- **Lâmina** para cima: 200 de largura, z 1800 a 2100, 18 de espessura, ombros caídos, meio cavado em 8.
  Seis voltas de couro de 24 a prendem na haste, de z 1800 a 1850.
- **Sapata de bronze fosco** de 62 no fio de cima, com o **canto de fora quebrado** (falta 60 × 45).
- **Rachadura aberta** de 14 × 130 que desce do canto quebrado, costurada em X com corda de 9. É o vazio.
- O gancho do sino é um cravo torto. O sino é de bronze fosco.

### 2. Tenebrário de Finados
O tenebrário é o castiçal em triângulo cujas velas se apagavam uma a uma no ofício de trevas, como os irmãos.
- **Haste** com 2 cintas de ferro rebitadas, em z 1440 e 1560. Pega de couro marrom.
- **Armação** de ferro martelado em triângulo, barra de 14 × 14: base em z 1835, de x -165 a +165, e vértice
  em z 1975. Vazia no meio. Ao longo de x, para ler de frente.
- **5 velas** Ø 30 em pratos de Ø 46:

| x | base z | topo z |
|---|---|---|
| -140 | 1885 | 1915 |
| -72 | 1930 | 2010 |
| 0 | 1975 | 2140 |
| +72 | 1930 | 2060 |
| +140 | 1885 | 1965 |

- Todas apagadas, com pavio preto e escorrido de 12. **A do meio está inteira:** é a dele.

### 3. Duas Penas
As penas que escrevem o Livro dos Defuntos, em aço. O crânio do abade fica entre elas.
- **Duas penas** em V, ao longo de x, espelhadas. Raque em (|x|, z): (20, 1832), (62, 1872), (104, 1915),
  (122, 1960), (134, 2050), (126, 2145). Raque de **latão** Ø 14; barbas de aço de 6 de espessura, 38 para fora e
  14 para dentro, cada pena girada 20° para trás para não ser uma folha chata.
- **Contorno de pena, e não de asa:** 3 cortes de 12 nas barbas de fora. A pena de fora (-x) é inteira, até z 2145. A do
  lado do corpo (+x) está **cortada na diagonal**, como pena apontada, e acaba em z 2060.
- **Crânio** com a origem em (0, -4, 1964), rosto erguido 15°, boca atada com tira de couro. Sobram uns 20 de vazio de cada lado.
- **Ponteira** em bico de pena de aço, 44 × 130, com a fenda manchada de tinta. Sino de latão.
- Luz: só as órbitas.

### 4. Báculo do Abade
Báculo em **tau** (T), outra forma de bastão de abade da época.
- **Nó** de aço escurecido Ø 78 × 70 em z 1560, com arabesco dourado, aros de ouro e **4 janelas de quatro lobos** Ø 36,
  cada uma com um osso da mão. Virola e ponteira também gravadas.
- **Dois braços** espelhados ao longo de x. Centro (x, z): (0, 1850), (40, 1872), (76, 1886),
  (112, 1884), (140, 1870), (148, 1848), (138, 1823), (112, 1812), (88, 1822), (82, 1842). Seção de
  30 × 24 no meio, 16 na voluta e 14 na ponta, que acaba num broto de videira. O olho da voluta fica
  vazio, com uns 45.
- **Crânio** no alto do T: origem em (0, -2, 2033), rosto erguido 15°, sobre um cálice de ouro que sai do coxim. Coxim de ouro de z 1865 a 1915 e **aro
  de ouro** de 22 na testa. A tira do queixo vira galão de ouro.
- **Vivo:** uma tira de pergaminho de 20 × 110, com um nome escrito, atada à asa do sino.
- Luz: só as órbitas.

### 5. Lanterna dos Mortos
- **Base** de prata Ø 250, z 1800 a 1830. **Telhado** boleado Ø 262, z 2050 a 2150, com uma faixa escura de 34
  cheia de runas acesas.
- **5 colunas que são fêmures** de osso prateado (Ø 16, cabeças de 26, capas de prata), a 108 do eixo, em
  60°, 120°, 180°, 240° e 300° (0° = frente). **Falta a da frente**, e é por ali que o crânio aparece.
- **3 velas de cristal** atrás do crânio: Ø 32 em x -44 e +44, y +78, e Ø 25 em x 0, y +83, da base (z 1830) até 150, 190 e 130 de
  altura, com a chama dentro. O **crânio** tem a origem em (0, -32, 1950), rosto erguido 10°, boca atada.
- **Três brancos que não se confundem:** crânio em `osso_cranio` #D8C69C, fêmures em `osso_femur` #93A9B0, foscos, e a prata, que reflete.
- Na haste, os 41 talhos acendem no fundo.
- **Vivo:** a chama treme e as runas pulsam em 4 s.

### 6. Voz do Abismo
Tem haste própria: a coluna inteira, em osso negro, com uma rachadura violeta que sobe até a virola.
- **Haste:** 14 vértebras de z 100 a 1020 e 3 de z 1300 a 1590, corpo Ø 44, processos até 35 do eixo. A
  pega é igual às outras. De z 1600 a 1795 é osso liso de Ø 40.
- **6 costelas** que abrem em garra e não se fecham. Distância ao eixo e z: (22, 1805), (88, 1835),
  (140, 1895), (161, 1970), (156, 2050), (128, 2112), (106, 2145). Seção de 26 × 16 na raiz e 12 na ponta
  redonda. Ângulos (0° = frente, + = lado do corpo): ±55°, ±110° e ±160°. **Todas seguem a mesma curva e
  cada uma para numa altura:**

| Ângulo | -55° | -110° | -160° | +160° | +110° | +55° |
|---|---|---|---|---|---|---|
| topo z | 2080 | 2145 | 2120 | 2090 | 2040 | 1980, partida |

- **Crânio** negro com a origem em (0, -4, 1990), rosto erguido 15°, e a **boca aberta 26**. A tira arrebentou: as duas pontas
  pendem, com 60 e 40, rígidas.
- **Luz violeta:** órbitas, fundo da boca e um canal de 14 na face de dentro de cada costela.
- **Vivo:** a luz bate em 1,2 s; a boca vai de 6 a 26 e volta, em 6 s (forma-chave `fala`); o badalo do sino é a
  ponta da costela partida (60), numa corrente curta.

## 6. Para os outros setores
**Props**
- Reescreve `cajado()`. `queixo_cajado()` deixa de mandar no sino: use (0, -72, 1790).
- Ordem: haste e pega (medir as folgas da mão), curva e crânio em cinza, teste da seção 4, resto.

**Modelador, no `design.json`.** Peças que mudam:

| Peça | Muda para |
|---|---|
| `cajado_haste` | haste torta com 3 nós, talhos e pega de couro (seção 3.1) |
| `cajado_ponteira` | sapata da pá (3.2) |
| `cajado_amarras` | vira `cajado_virola`: virola, gancho e raízes (3.3 e 3.4) |
| nova: `cajado_espinha` | 11 vértebras, `osso`, subparte do tutano em `tinta_preta` (3.5) |
| nova: `cajado_linho` | `cinza_mortalha` (3.1) |
| `cranio_abade` | escala 0,92, boca fechada, tira de couro (3.6) |
| `cranio_abade_orbitas` | lentes maiores e a lente do Tomé (3.7) |
| `campainha` | só o ponto de prender |

Nenhuma cor nova. Tudo rígido em `RightHand`, menos o sino. Não aparece nada flutuando.

**Animador.** A cabeça agora chega a uns 160 mm do eixo (era cerca de 120). Medir de novo contra o
capuz e o chão, mais ainda na morte.

**Materiais.** O degradê da madeira para o osso, nas vértebras 1 a 5, é o que mais importa.

**Roteirista.** A âncora 1 ainda diz que o crânio é preso por tiras e arame. A âncora 3 fala da cauda e
a 8, das almas.
