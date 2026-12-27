# Venâncio Cardo: armadura de manto comprido e capuz alto

Duas ideias, **A** e **B**, para o dono do projeto escolher uma. Para máquina: [`design-manto.json`](design-manto.json).
Um visual só, sem níveis. Convenções do `../kits.md`: frente = -Y, esquerda dele = +X, medidas em mm, alturas (z) em m. Ângulos: 0° = frente, 180° = costas.

**São números de papel.** Nada foi modelado nem renderizado. Alturas na pose parada, salvo indicação. Câmera de 42°, 11 mm por pixel. O que está marcado (novo) é história inventada aqui.

| | **A. Manto de Finados** | **B. Manto do Cardo** |
|---|---|---|
| Contorno numa frase | um **sino**: estreito em cima, largo em baixo, sem ombros nem cintura | uma **flor de cardo**: coroa larga em cima, cintura fina, manto em folhas |
| Capuz | de pano, assente na cabeça, com a beira caída para a frente | redondo e alto, dentro de uma coroa de folhas duras |
| Cor | azul de lã tingida, com um fio claro a toda a volta | ameixa escura, com folhas cor de chifre |
| Quem a usaria | quem fica atrás e manda os mortos à frente: parece um cortejo de um homem só | quem entra no meio da luta e não quer que lhe toquem |

## 1. O que vale para as duas
**O problema de hoje.** Todas as armaduras dele têm cabeça redonda, ombros, cintura fina e saia em cone. Muda a cor e a beirada, e o boneco continua o mesmo.

**Comprimento: o manto acaba 210 mm acima do chão atrás e 300 aos lados**, a meio da canela.
- É comprido: cobre 1,17 m dos 1,38 do ombro ao chão. De costas ocupa uns 100 px dos 146 da figura.
- Não arrasta. Sobra altura para andar, correr e dobrar os joelhos.
- Deixa ver por baixo a barra clara da saia, uns 5 px. Sem ela, manto e chão juntam-se numa mancha.
- Acaba 15 acima da Barra pesada (linha Do Claustro). As duas podem usar-se juntas.

**Capuz alto, sem ponta.** Nada pende dele. Em T-pose a A sobe até z 1,825 (o primeiro desenho, 1,93) e a B até 1,86; hoje são 1,77. Nenhuma passa da altura que o `../kits.md` já dá à cabeça (1,93).

**O manto é só de costas.** Abre à frente e os braços passam sempre por fora. Fechado a toda a volta, seria furado pelos braços a cada golpe.

**O que acontece à roupa atual**
| Peça | Na forma mais barata | |
|---|---|---|
| Túnica, saia, manga larga | **ficam**, à vista à frente | a barra clara também |
| Capuz atual | **esconde-se** | o novo passa 8 por fora; um forro preto tapa-o pela frente, até à beira da boca |
| Mozeta | **esconde-se** | a romeira nova passa 8 a 14 por fora (5 na nuca) e desce 30 mais |
| Escapulário | frente **fica**; costas **escondem-se** | |
| Ombreiras, correias, coluna do nível 0 | **saem** | já são do encaixe `peito` |
| Corda, cinto, livro, tinteiro, crânio, terço | **ficam** | |

## 2. A. Manto de Finados
**Quem o usa:** o copista que ficou sozinho para enterrar toda a gente e veste o luto por quarenta e um.

**A ideia.** O manto dos carpideiros dos túmulos da Borgonha, sem rosto e todo pregas, com o capuz fundo do capote dos Açores. O contorno acaba por ser o da campainha dele.

**A luz (novo).** Na beira de dentro do capuz ele escreveu, com a tinta de cinza, os nomes dos irmãos. É uma linha acesa por cima do rosto; com as brasas dos olhos, a única luz da armadura. Traços de pena, sem alfabeto.

### O que se vê a 42°
| | Hoje | A | O que nenhuma outra tem |
|---|---|---|---|
| **De frente** | capuz de 24 px com uma fresta escura | capuz de **27 px**, 4 mais alto, com a boca preta, dois olhos acesos e a linha verde-água por cima | é a única em que se vêem os olhos na câmera do jogo |
| **Ao nível da cintura** | 30 px de corpo, com vãos junto aos braços | **64 px**: o manto enche os vãos por trás | a cintura some do contorno |
| **Em baixo** | 67 px | **82 px** | a mais larga no chão |
| **De lado** | cabeça, pescoço, costas e saia, com degraus | **uma linha só**, do alto do capuz à barra; 77 px de fundo contra 67 | só a nuca marcada, sem cintura |
| **De costas** | capuz redondo, ombros, painel preto | uma peça de 101 px de alto, pregas do pescoço à barra | não há ombros nem painel |

### As cinco peças
**Cabeça: Capelo** (refeito a 2026-12-27: o arco de 380, armado em ferro, foi recusado por desproporcional)
- **Capuz de pano** que assenta na cabeça. Largura 301, menos de metade da romeira. Alto a z 1,756 parado, 41 acima do capuz de base; em T-pose 1,825.
- **Boca** de 206 × 227 pela beira, com os olhos a meio. A beira do alto cai para a frente num bico macio, 52 à frente do capuz de base.
- De lado lê-se o crânio e a nuca. Três dobras grandes de cada lado; o pé, de 467, pousa na romeira.
- **Debrum** de linho cor de osso, 20, com ponto preto. Sem armação de ferro.
- **Beiço** preto de 13 com a escrita a 62%: #3DFFC4, força 0,9 no alto, apagada abaixo de z 1,53.
- **Fundo** preto até à boca do capuz de base, com duas brasas que são os olhos na câmera de 42°. **Gola** preta do queixo até debaixo da romeira.
- Pesos: 100% `Head`; só o pé segue a romeira.

**Peito: o manto**
- **Romeira** sobre os ombros, caída, sem ombreira: acaba em z 1,24, com 560 de largura.
- **Manto**, cosido por baixo dela, de +115° a -115° pelas costas:

| z | Meia largura na beira | Distância às costas | Beira da frente |
|---|---|---|---|
| 1,24 | 270 | 200 | ±110° |
| 1,00 | 350 | 240 | ±115° |
| 0,75 | 390 | 320 | ±115° |
| 0,21 atrás; 0,30 aos lados | **450** | **480** | ±115° |

- **Oito pregas** largas, em canudo, que nascem na nuca e abrem para baixo: 12 de fundo no ombro, 50 na barra. **Vale escuro e crista clara pintados.**
- **Debrum de osso de 34 nas duas beiras e na barra**, a continuar o do capuz. É ele que desenha o contorno contra o chão escuro.
- **Fecho:** duas mãos de esqueleto, de ferro, que se agarram no peito. 120 × 60, z 1,30, 11 × 4 px. É a peça de perto.
- **Costas:** sete vértebras grandes, 90 de largura (8 px), no eixo, de z 1,20 a 0,80. É a marca dele, passada para fora do manto.

**Braços: Punhos de luto.** Lã azul enrolada, de 22 a 140 acima do punho, 12 de altura, dois aros de ferro de 14. Janela de 24 × 84 no direito, para a veia acesa.

**Cintura: Abas.** Duas tiras da mesma lã, pendentes do cinto a ±46°, de z 0,90 a 0,16; 140 de largura até passar o livro (z 0,54) e 240 em baixo. Trazem o azul para a frente. Moles, 5 de espessura, com os pesos da saia. Beiras de 3 junto ao livro, ao tinteiro e ao escapulário.

**Pés: Botas de cortejo.** Couro preto liso, biqueira redonda de ferro, sola de 12. Quase não se veem.

| Superfície | Cor | Crista / vale | Rugosidade |
|---|---|---|---|
| lã azul (dominante) | #3F5468 | #6B8297 / #1D2833 | 0,95 |
| linho do debrum | #CBBE9C | sujo #8F8771 | 0,90 |
| forro e avesso | #1F1E24 | | 0,96 |
| ferro | #4C5056 | quina #8A8E93 | 0,48; metal 0,65 |
| vértebras | #CBBE9C | vale #6E6450 | 0,70 |
| escrita | #3DFFC4 | | emissão 1,5 |

**Pano novo:** capelo, romeira, manto, abas, punhos. **Armadura:** mãos de ferro, aros, biqueiras.

## 3. B. Manto do Cardo
**Quem o usa:** o filho do cardador, que voltou ao nome da família quando deixou de ser irmão de alguém.

**A ideia.** "Cardo" é a alcunha do pai, e com cabeças de cardo-penteador se puxava o pelo ao pano de lã. A armadura é essa flor seca: folhas duras à volta de um botão. É só dele, e não é símbolo de igreja.

**A luz.** Um anel fraco no fundo da coroa, entre as folhas e o capuz, visto de cima por todos os lados (#3DFFC4, força 1,2). Na raiz de cada folha está um nome (novo).

### O que se vê a 42°
| | Hoje | B | O que nenhuma outra tem |
|---|---|---|---|
| **De frente** | cabeça sobre ombros | **coroa clara de 49 px**, que passa 12 px acima do capuz | um leque atrás da cabeça |
| **Ombros** | 55 a 67 px, em placas | 65 px, em folhas viradas para fora | a beirada é de folhas largas, não de placas |
| **Cintura** | 30 px | **30 px: continua fina** | contraste forte com o topo |
| **De lado** | capuz em gota | taça aberta à frente, capuz a sair dela | |
| **De costas** | painel preto | **cinco folhas compridas**, separadas da coxa para baixo; o capuz sai 17 px da coroa | a barra é recortada |

### As cinco peças
**Cabeça: Capuz do Cardo.** Redondo, 290 de largura, **90** acima do atual, com seis gomos e costura grossa. Boca preta, debrum de 24 cor de chifre. Sem armação nem ponta.

**Peito: a coroa e o manto**
- **Coroa:** 13 folhas em duas filas, 7 atrás e 6 à frente delas, de +125° a -125° pelas costas; aberta à frente. Cada uma 130 × 300 × 6, ponta romba de raio 12, os últimos 40 virados para fora. Tamanhos desiguais, ±15%.
- Diâmetro 380 na base e **540** no alto; z 1,70 atrás, a descer para 1,52 à frente. 100% `Spine2`.
- **Ombros:** três folhas por lado, deitadas para fora, em `Shoulder` e `sec_ombro_*`. Largura total 720.
- **Romeira** curta por baixo, como na A.
- **Manto em cinco folhas** cosidas até z 0,80 e soltas daí para baixo: 170 de largura em cima, 210 em baixo. A do meio acaba em z 0,21, as outras em 0,30 e 0,42, em ponta romba.
- **Costas:** a folha do meio leva sete vértebras como nervura.
- **Fecho:** um botão de cardo em ferro, Ø 70.

**Braços: Punhos de folha.** Três anéis de folhas curtas, sobrepostas para o cotovelo; 22 a 140 acima do punho, até 14 de altura. A mesma janela.

**Cintura: Cinta de folhas.** Três folhas por lado, de ±78° a ±143°, z 0,945 a 1,050, abertas até 26. É o lugar da Bacia: não toca na saia.

**Pés: Botas de raiz.** Couro escuro e três folhas curtas sobre o peito do pé.

| Superfície | Cor | Crista / vale | Rugosidade |
|---|---|---|---|
| lã ameixa (dominante) | #5B3B50 | #8A6480 / #2B1B27 | 0,95 |
| folhas (couro cozido e raspado) | #BDB394 | raiz #5E4A3E | 0,60 |
| forro e avesso | #1F1E24 | | 0,96 |
| couro | #2B2119 | | 0,65 |
| ferro | #4C5056 | quina #8A8E93 | 0,48; metal 0,65 |
| vértebras | #CBBE9C | vale #6E6450 | 0,70 |
| anel aceso | #3DFFC4 | | emissão 1,2 |

**Pano novo:** capuz, romeira, manto. **Armadura:** coroa, ombros, punhos, cinta, botas.

## 4. Ao lado das outras
| Armadura | O que se vê hoje | A distingue-se por | B distingue-se por |
|---|---|---|---|
| Couro | castanha, beirada mole | não tem ombros; azul | coroa clara |
| Aço com penas | clara, pontas para baixo nos ombros | sem pontas nenhumas | **a mais parecida:** pontas também, mas para cima e à volta da cabeça |
| Ouro | escura e dourada, crista baixa | altura do arco | sem brilho de metal |
| Prata com cristais | clara, luz na nuca e nos ombros | a luz é só em volta do rosto | luz no fundo da coroa, folhas foscas |
| Metal negro, garras violeta | preta, garras a abraçar o capuz | lisa, larga em baixo | **cuidado:** as duas têm pontas em volta da cabeça; aqui são 13, largas e claras |
| Do Claustro | branca, preta, barra grossa | um triângulo só, e não anéis | recortada, e não redonda |
| Da Cova | ocre, um X e pregos | sem X, uma peça de pano | sem corda, simétrica |

Em preto chapado, a A não se confunde com nenhuma. A B precisa de ser vista ao lado da de aço e da negra.

## 5. Custo
| Caminho | O que se faz | O que se ganha | O que custa |
|---|---|---|---|
| **1. Barato: vestir por cima** | manto, romeira e capuz novos sobre o corpo de hoje. O pano **copia os pesos** do que está por baixo: mozeta em cima, escapulário das costas no meio, `sec_barra` da saia em baixo | **o mesmo contorno**, nas cinco peças soltas, a misturar com as outras | nenhum corpo, osso ou ação nova. O manto mexe-se com a saia, e não por si |
| **2. Médio: segundo corpo** | `corpo.glb` sem capuz, mozeta e costas do escapulário | menos camadas; na A, **os olhos acesos devem ver-se da câmera do jogo** | mais um ficheiro a refazer sempre que o corpo mudar. As peças de cabeça e de peito das outras linhas assentam no capuz e na mozeta: deixam de servir com ele |
| **3. Caro: manto com vida própria** | 12 a 15 ossos novos e pano simulado | atraso e balanço verdadeiros | esqueleto novo e **todas as 29 ações** recalculadas |

**Proponho o 1.** O escapulário das costas já faz essa mesma ligação, do ombro à barra. O caimento vem das pregas desenhadas, e não da simulação. O 2 fica para depois, se na prancha se sentir falta dos olhos.

- **Por que hoje não se veem os olhos:** a 42°, a beira do capuz tapa-os (`../conceitos/foice_1_formas.png`). Com o arco faltam 108 de altura livre acima deles e há uns 290, mas o capuz antigo, por dentro, continua a tapar. **Resolvido na peça** com duas brasas no fundo preto, sem segundo corpo.
- **O manto nasce do `corpo.glb` leve**, na versão leve, como a Barra pesada; senão a saia fura-o.
- **A romeira tem de cobrir toda a mozeta:** na leve, a roupa debaixo dela foi cortada e há buracos.

### Triângulos, versão leve
| Encaixe | A | B | Teto |
|---|---|---|---|
| cabeça | 1 700 | 1 500 | 1 850 |
| peito, com o manto | 4 490 | 4 858 | 4 950 |
| braços | 1 050 | 1 100 | 1 150 |
| cintura | 900 | 950 | 1 050 |
| pés | 700 | 750 | 850 |
| **soma** | **8 840** | **9 158** | 9 850 |
| com corpo (16 250) e a arma mais pesada (3 950) | **29 040** | **29 358** | 30 000 |

Na cheia: A 26 600, B 26 900, contra 30 000 do conjunto. Continuam 7 desenhos, um material por peça. Pregas, debrum, ponto e escrita vão na textura.

## 6. Riscos
*Contas do primeiro desenho, com o arco. As da peça feita, com o capuz de pano, estão no `LEIA.md`.*

| Onde | A | B |
|---|---|---|
| **Corrida** | cabo da arma cruzado à frente do corpo; **o castiçal, a arma mais larga, passa hoje a 40 do capuz**, e o arco é mais alto e 60 mais largo de cada lado | igual para o capuz; a coroa tem 540 de largura: **pior** |
| **Esquiva (`dash`)** | **o pior caso:** o castiçal passa hoje a 37 do capuz, e o braço esquerdo vai para trás com a manga, contra a beira do manto | a coroa fica no caminho do cajado |
| **Golpes em giro** (`attack_3`, `scythe_spin`) | o manto sobe com a saia; o cabo da foice passa hoje a 18 da saia, e a barra sai mais 80 de cada lado | folhas soltas podem cruzar-se |
| **Queda** (`death`) | o manto cobre-o, e isso é bom. **O arco pode entrar uns 60 no chão** | a coroa entra no chão e trava a cabeça: **pior** |
| **Cajado de 2 m** | parado, sobram uns 60 a 90 entre a cabeça dele e o arco | uns 50 a 80 entre a haste e as folhas do ombro |
| **Foice** | parada, longe; nos giros, medir a barra direita | as mesmas contas, mais a coroa |
| **Varinha** | sem problema: fica à frente | sem problema |
| **Livro aberto** | sem problema: o manto está atrás do braço | sem problema |
| **Livro da cintura** | acaba a 100° e o manto começa a 115°: folga curta ao correr | igual |
| **Outras peças de cabeça** | devem servir todas com o manto A, no caminho 1 | **as dos níveis 3, 5 e 6 devem bater na coroa** |
| **Mão esquerda** (rolo, candeia, relicário) | pendem a +125°: **ficam debaixo do manto** | igual |
| **Rosto ao alto** (`ult_tenebrae`) | a nuca do arco encosta na romeira | a nuca bate na coroa |

**Se bater:**
- **Barra:** a beira direita recua de -115° para -130° abaixo de z 0,90.
- **Arco:** baixa de 160 para 120. Menos do que isso já não é capuz alto.
- **Coroa da B:** de 540 para 460, e perde parte da graça.

**Medir antes de pintar.** Uma forma cinzenta, nas 29 ações, com o cajado, o castiçal e a foice. Começar por `dash`, `run-loop`, `attack_3`, `scythe_spin` e `death`.

**O que pode parecer mal**
- **A, touca de freira ou de aia.** Evita-se com o arco mais estreito no alto, os lados fechados e a boca preta e funda.
- **A, gordo.** A frente fica aberta e a cintura vê-se por dentro. Nunca mais de 900 na barra.
- **B, gola de vampiro ou girassol.** Folhas desiguais, tortas, sem brilho.
- **B, ameaça de recusa:** ele já rejeitou peças rígidas que abrem em boca de sino, e a coroa abre.

## 7. Para a prancha
1. As duas em **preto chapado**, de frente, de lado e de costas, junto com as sete atuais. É a prova que decide.
2. A cores, a 42°, com o cajado, de frente e de costas; e uma a correr.
3. No tamanho do jogo, 11 mm por pixel, sobre chão escuro.
4. Peças de perto: capuz, fecho e costas.

**Decidir**
1. A ou B.
2. Os objetos da mão esquerda: proponho pendurá-los por fora do manto, no mesmo ângulo.
3. As histórias marcadas (novo): nomes escritos no arco; nomes na raiz das folhas.

## 8. Recomendação: **A, Manto de Finados**
1. É o que pediste ao pé da letra: manto comprido e capuz alto. Muda o boneco inteiro, dos pés à cabeça.
2. É uma forma grande e simples, com um fio claro à volta: reconhece-se de frente, de lado e de costas.
3. A B é mais agressiva, mas a coroa bate no cajado, no chão e noutras peças: dá mais trabalho e muda menos.

## 9. Referências
Só li resumos de busca (25/12/2026). As páginas não abrem daqui e não vi imagens.

| O quê | Fonte | O que ficou |
|---|---|---|
| Carpideiros do túmulo de Filipe, o Audaz: rosto escondido pelo capuz, pano até ao chão em pregas fundas. É o pano que mostra o luto | [Smarthistory](https://smarthistory.org/?p=4506), [Museu de Cleveland](https://www.clevelandart.org/print/art/1940.128) | A: pregas a prumo e rosto que não se vê |
| Mantos pretos com capuz nos funerais da Borgonha | [Open University](https://oro.open.ac.uk/81920) | A: é roupa de luto verdadeira |
| Capote e capelo dos Açores: capuz largo armado em arco com barba de baleia, manto redondo até aos pés, azul-escuro ou preto | [Rare Historical Photos](https://rarehistoricalphotos.com/azores-hooded-capes/), [Museu de Angra](https://museu-angra.cultura.azores.gov.pt/en/?p=19834) | A: o arco armado e o azul. **É muito posterior a 1350**, e a origem é discutida |
| Manto de Bocksten, meados do século XIV: meio oval, apertado no ombro direito | [Book and Sword](https://www.bookandsword.com/resources/fashion-in-the-age-of-datini/bocksten-cloaks/) | o manto comprido de homem é da época; o fecho no ombro não serviu, prendia um braço |
| Cabeças de cardo-penteador para levantar o pelo da lã | [Wikipedia](https://en.wikipedia.com/wiki/Teasel), [Handwoven](https://handwovenmagazine.com/all-about-the-teasel-hand/) | B: a flor e o ofício do pai |
| Diablo IV: formas grandes na armadura, e corta-se o que atrapalha a leitura na câmera de cima | [GameSpot](https://gamespot.com/articles/diablo-4s-art-direction-emphasizes-hand-crafted-details-plenty-of-customization-and-just-enough-realism/1100-6493411/), [Blizzard](https://news.blizzard.com/en-us/article/23665024/diablo-iv-quarterly-updatejune-2021) | uma forma grande por ideia |
| Diablo IV: conjuntos do Necromante com mantos compridos e escuros e placas de osso | [Guided.news](https://guided.news/en/guides/diablo-4-necromancer-armor-all-sets-at-a-glance/) | só o tema: manto escuro é do género. Nenhuma peça copiada |

**Sem fonte, invenção:** escrita acesa no arco, mãos de ferro, coroa de folhas de couro, o azul como cor de luto dele.

## Log
- 2026-12-25 — Designer: primeira versão, duas ideias para escolher.
