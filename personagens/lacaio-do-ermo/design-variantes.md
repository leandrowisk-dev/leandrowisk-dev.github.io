# Lacaio do Ermo — Variantes, elite e ações novas

Complementa o [`design.md`](design.md). **O lacaio aprovado não muda.** Tudo aqui usa os mesmos 58 ossos, as mesmas ações e o mesmo atlas.
Medidas em milímetros, partindo do **modelo pronto** ([`modelo.md`](modelo.md)), não do primeiro desenho. Esquerda e direita são as dele.
Frente = -Y, esquerda dele = +X, chão em z 0. `s` = distância na capa a partir da gola, ou no cabo a partir da ponta de baixo.
Poses e pixels são **calculados** (17 por pixel, a 64 px); nada foi renderizado. Dados para máquina: [`design-variantes.json`](design-variantes.json).

## 1. Os quatro, lado a lado
| | Contorno visto de cima | O que se lê em cinza | Triângulos, leve |
|---|---|---|---|
| **Comum** (aprovado) | disco redondo, 40 × 25 px | anéis iguais | 3 968 |
| **Rala** | **estrela**: disco com sete falhas de 3 a 4 px | dentes claros com escuro no meio | 3 880 |
| **Remendada** | disco redondo, **com um quarto escuro** no ombro direito | mancha de 15 × 12 px | 3 980 |
| **Elite** | **asa**: 54 × 28 px, quase o dobro de largo que de fundo | três degraus, beira clara, lâmina comprida | 3 970 |

O risco verde-água é igual nos quatro. Ninguém ganha cor nova.

## 2. Capa rala
**Ideia:** a mais velha. O junco foi caindo pela estrada e ninguém o repôs.
- **Camada de cima:** inteira até s 215, a segunda amarração. Dali à beirada, **um feixe em cada quatro acaba curto**, em s 235, com corte seco.
- **Camada de baixo:** cinco feixes em falta, com **vão real** de 45 a 70 de largura, de s 330 à ponta. Dois à esquerda, um à direita, dois nas costas; nunca dois seguidos.
- **Beirada:** varia ±45 (a comum, ±35). Nas pontas os feixes afinam para 70% da largura.
- **Amarração:** a terceira corda continua inteira por cima dos vãos: é ela que mostra o que falta. Uma ponta solta de 60 nas costas, presa ao painel.
- **Tons:** as mesmas tiras do atlas. Só usa a tira mais murcha das três (`tira_*_2`) em metade dos feixes.

**Limite que não se negocia:** o corpo não tem ombros, omoplatas nem costelas 1 a 5, e na leve o úmero só existe da metade para baixo. **Nenhum vão acima de s 330.** Atrás dos feixes curtos de cima
está a camada de baixo; confira nos quatro lados e no `attack` 14 e 20.
Os vãos ficam a 25 ou mais das bordas dos painéis e dos dois cortes de trás.

## 3. Capa remendada com linho
**Ideia:** esta alguém consertou. O pano é a mortalha do dono, e o ponto é o mesmo do antebraço.
| Remendo | Onde | Tamanho | Osso |
|---|---|---|---|
| **1, o que se vê** | ombro direito, de 40° a 105° da frente, s 120 a 335: passa da beirada de cima | 270 × 215 | `sec_capa_D` |
| 2 | costas, à esquerda, de 140° a 170°, s 230 a 400 | 150 × 170 | `sec_capa_T` |
| 3 | debruado na borda esquerda do V, s 120 a 400 | 45 × 280 | `sec_capa_E` |

- **Forma:** quadriláteros tortos, sem dois cantos iguais, borda virada de 10, pano de 3, assentado **5 acima da crista** dos feixes. O relevo dos feixes passa por baixo: o pano sobe e desce 4 a cada um.
- **Costura:** ponto grande de linha preta, 16 a cada 22, afundado 3. Na cheia em relevo; na leve só na cor.
- **Cor:** `cinza_mortalha`, com a borda #7A766F. Escuro sobre claro: 0,13 contra 0,26.
- **Peso do vértice:** copie o do junco por baixo. O remendo 1 não chega aos 100° onde a camada de cima começa a dividir o peso com as costas: **pare em 98°** se ele esticar no `attack`.
- **O junco escondido debaixo dos remendos sai da malha** e paga os triângulos deles.
- **Sem textura nova:** a UV repete um pedaço liso do bloco do linho. A costura preta usa a linha da bainha já pintada.

## 4. O que mais varia sem custo
Quem faz é o jogo, por instância. Sorteie uma vez, ao nascer.
| O quê | Quanto | Cuidado |
|---|---|---|
| **Capa** | três malhas; nunca duas iguais lado a lado. Em 14: 6 comuns, 4 ralas, 4 remendadas | — |
| **Altura** | escala de **0,94 a 1,02** (1,52 a 1,65 m) | multiplique a velocidade do passo pela mesma escala, senão o pé patina. Acima de 1,02 confunde com o elite |
| **Tom do junco** | três: neutro (1; 1; 1), chuva (0,84; 0,87; 0,90), palha seca (1,10; 1,02; 0,86), multiplicados sobre a cor linear | **só no junco**: o material é um só e tingir tudo mudaria o osso e o risco. A máscara já existe: é o retângulo de UV do junco, x 4 a 460 e y 4 a 788, no atlas de 1024 |
| **Cabeça** | giro fixo de **±12°** somado a `Head` | é o que mais aparece de cima: os riscos deixam de ser paralelos. Só em `idle-loop`, `walk-loop` e `run-loop` |
| **Inclinação da capa** | só **para fora**: `sec_capa_E` 0 a 5°, `sec_capa_D` 0 a 2°, `sec_capa_T` 0 a 8° | nunca incline `sec_capa` inteira: há quadros com 6 de folga ao braço, e 4° comem 21. À direita é pouco por causa do cabo. Desligue nos golpes, no `hit`, no `carry-loop`, na `death` e no `spawn` |
| **Ritmo** | começar em quadro sorteado; velocidade de 0,93 a 1,07 no `idle-loop` | sem isso, 14 capas mexem juntas |
| **Direção** | ±7° na formação | — |

Três capas × três tons × três alturas dão 27 figuras, sem contar cabeça e ritmo.
**O que não varia:** o risco (cor, largura, força), a roçadoura e o lado da mão.

## 5. Elite: "o mandador"
### De onde ele vem
Toda malta de roçadores tinha um mandador: ia à frente, marcava a linha do corte e levava a ferramenta maior. O desta morreu no abrigo com os outros. É **um dos vinte e três**; a conta não muda. Venâncio
nem o nome dele perguntou, e pôs-lhe duas capas porque é a peça melhor. Não é ninguém vivo nem com nome no jogo, e não tem ligação com o Capataz.
Se aparecerem dois, o segundo é o homem que fechava a linha, da mesma malta e com a mesma capa (`roteiro.md`).

### A marca de silhueta: ombros de asa
Uma segunda capa, curta e larga, por cima da comum. **O disco vira asa: 920 de lado por 560 de fundo**, contra 660 × 510. De cima, ele não é um comum maior: é outra forma.

| Camada | s | Raio lado / frente / costas | z da beirada, lado | Muda? |
|---|---|---|---|---|
| Baixo | 205 a 432 | 330 / 240 / 270 | 1080 | **igual à aprovada** |
| Meio | 150 a 315 | 285 / 205 / 235 | 1185 | igual; a parte escondida, acima de s 150, sai |
| **Asa** | 0 a 415 | **460 / 200 / 250** | **1235** | nova |

- **Perfil da asa:** sai da gola quase plana, 10° de queda até x 380 (passa ~20 acima da quebra da capa do meio), e só então dobra para baixo. A ponta **não sobe**: não é ombreira de armadura nem chifre.
- **Planta:** estreita na frente e atrás, larga dos lados. Encolhe em **cintura** no V e nas costas, para o crânio e o anel de linho ficarem limpos.
- **Dezoito feixes** na cheia, catorze na leve, todos com as pontas alinhadas (±12): é capa nova, feita de uma vez. Duas amarrações, em s 130 e 270.
- **Beira clara:** as pontas cortadas, #B8B096, formam uma linha de 14 em volta da asa. Vale já é o da paleta; não é cor nova.
- **Sombra:** na beirada, a asa flutua 40 ou mais sobre a camada do meio. Pinte -45% por baixo dela, como já se faz entre as duas camadas.
- **Pesos:** até s 110 `sec_capa`; dali à ponta, `sec_capa_E` e `sec_capa_D`. Na frente e atrás, a mesma regra da camada de cima. Ao abrir o braço 50°, a ponta chega a z ~1480, a ~330 do crânio.
- **"Até o cotovelo":** a capa de baixo já para 13 acima dele. Mais comprida, o antebraço fura o painel: foi por isso que o modelo a subiu de 1045 para 1080. **A capa cresce para os lados, não para baixo.**
- **Linho:** a mesma volta, com o nó 15 mais largo e uma terceira ponta curta, de 220, presa em `sec_linho`.

### Roçadoura grande
**O cabo e o encaixe não mudam até s 1300.** Assim todas as pegas e poses continuam certas. Cresce só o ferro:
| | Comum | Elite |
|---|---|---|
| Total | 1640 | **1810** |
| Lâmina, comprimento | 340 | **510** |
| Largura: base, meio, antes da ponta | 62, 70, 45 | **66, 98, 60** |
| Bico | sai 78, raio de 95 | sai **128**, raio de 140 |
| Gancho | 48 × 26 | **66 × 42** |
| Fio claro | 9 | 14 |
| Na tela | até 20 px | até 30 px |

A lâmina segue a linha do cabo e o bico tem um quarto do comprimento dela: continua a não ser gadanha. Parado, a ponta sobe a z ~1300, à altura dos ombros e não da cabeça.
Confira o ferro contra o chão no `attack` 20 (ponta a z ~0,32 m), na `death` e no `spawn`, e contra a perna direita no `run-loop`.

### O resto
- **Escala no jogo: 1,06**, fixa (1,72 m ereto, ~1,64 parado). Não mais: ele não pode passar do capuz do dono.
- **Sem variação** de tom, altura ou inclinação. Um por cada sete, no máximo, e sempre à frente.
- Mesmo osso, mesmo conserto no antebraço esquerdo, mesmo risco e mesma força de luz.
- **Não incluir:** ombreira, elmo, chapéu, cinto, corrente, segundo risco, brilho maior, junco apontado para cima.

### Teste
A 52° e a 64 px, no meio de seis comuns, girado para os quatro lados: tem de ser achado em meio segundo, em cinza. Se de perfil a asa sumir, aumente o fundo das costas até 280, não a largura.

## 6. Triângulos
| Peça | Comum, cheia / leve | Rala | Remendada | Elite |
|---|---|---|---|---|
| Capa, com remendos ou asa | 3 538 / 1 186 | 3 250 / 1 098 | 3 600 / 1 198 | 3 950 / 1 380 |
| Roçadoura | 814 / 270 | = | = | 840 / 300 |
| Linho | 464 / 170 | = | = | 464 / 150 |
| Costelas | 722 / 214 | = | = | 560 / 170 |
| Coluna | 504 / 180 | = | = | 400 / 150 |
| Mãos | 1 084 / 356 | = | = | 1 000 / 300 |
| Pés | 800 / 252 | = | = | 800 / 180 |
| Demais peças | 3 958 / 1 340 | = | = | 3 958 / 1 340 |
| **Total** | **11 884 / 3 968** | **11 596 / 3 880** | **11 946 / 3 980** | **11 972 / 3 970** |
| **Teto** | 12 000 / 4 000 | idem | idem | idem |

No elite, costelas e coluna perdem só o que a asa esconde. Se não couber, corte o dedo do pé, nunca a beira da asa.

## 7. Um arquivo só (aprovado)
As quatro malhas têm o mesmo esqueleto, o mesmo atlas e as mesmas ações. Num único `_leve.glb`, com quatro malhas inteiras de um material cada, o jogo mostra uma por lacaio.
Conta: hoje 1,42 MB; cada malha a mais soma ~0,24 (calculado). **Quatro num arquivo: ~2,1 MB. Quatro arquivos: ~5,7 MB.** As ações novas somam-se uma vez só, e não quatro.
Isto passa o limite de 1,5 MB por lacaio, mas é o total dos quatro. Aprovado pelo Diretor: **arquivo novo**, sem mexer nos aprovados. Ele combina o tamanho com o Estúdio de Jogos.
No atlas, a lâmina maior usa o espaço livre do bloco da roçadoura; a asa usa as tiras de cima. Nada que já existe muda de lugar.

## 8. Ações novas
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. Mesmas regras das antigas: no lugar, começam e acabam no quadro 1 do `idle-loop`, e nunca erguem a arma só para ameaçar.
`az` = para onde a lâmina aponta (0 frente, -90 direita dele, 90 esquerda); `el` = subida; `p600` = ponto a 600 da ponta do cabo. São os canais de `animacao.py`.

| Ação | Quadros | Segundos | Acerto | O que é | Desenho visto de cima |
|---|---|---|---|---|---|
| `attack` (pronta) | 60 | 1,97 | 20 = 0,63 s | roçada baixa, direita para esquerda | meia-lua rente ao chão |
| **`attack_2`** | 37 | 1,20 | **13 = 0,40 s** | **pancada de cima**, curta, no ombro | uma linha reta à frente |
| **`attack_wide`** | 43 | 1,40 | **17–18 = 0,55 s** | **arco alto**, esquerda para direita | leque de 200° |
| **`carry-loop`** | 91 | 3,00 | — | sustenta a laje nas costas | só o crânio e a lâmina fora da pedra |

### `attack_2`: a pancada de rachar lenha
| Quadros | O que acontece | `az` / `el` | Mãos |
|---|---|---|---|
| 1–4 | o cabo sai do chão; a esquerda desce a s 620, a direita a 900; o tronco gira 35° para a direita | | |
| 8 | **no alto**, atrás do ombro direito, ponta a z ~1760 | -130 / 60 | direita (-260, -340, 1120) |
| 9 | segura um quadro | | |
| 10–13 | passo de 160 com o pé esquerdo; o corpo cai em cima do cabo e a lâmina desce, **bico primeiro** | 10 / 30 | |
| **13** | **contato em s 1500: (-80, -970, 1435)** | 10 / 30 | direita (-160, -500, 1160); esquerda (-202, -261, 1020) |
| 14–16 | trava; a lâmina para em z 1150 | 10 / 12 | |
| 17–37 | recolhe pela direita; o cabo toca no chão no 33, com som | | |

- Dano do 12 ao 14; cancelável do 20. `p600` no 13: (-205, -244, 1010).
- **O cabo passa pela direita da bacia**, com ~95 de folga. No meio, atravessaria o osso.
- No alto, a arma fica fora da capa: 60 ou mais. Braços até 60° à frente; os painéis copiam-nos.
- Tronco ainda 20° para a direita no contato: é o ombro esquerdo que avança. Se faltar alcance, aumente o passo.

### `attack_wide`: abrir clareira
| Quadros | O que acontece | `az` / `el` | `p600` |
|---|---|---|---|
| 1–8 | a vara sobe a prumo à frente dele e **tomba para a esquerda**. Não varre: vai pelo alto. As mãos correm para baixo: esquerda s 120, direita 480 | passa por `el` 85 no 5 | (0, -420, 1000) no 5 |
| 9–11 | **segura** à esquerda, lâmina a z ~1750: é o aviso | 95 / 44 | (360, -420, 1020) |
| 12–23 | bacia, tronco e braços desenrolam; varre **da esquerda para a direita** | 95 → -105 | |
| **17–18** | **passa pela frente, na altura do peito e da cara** | 0 / 36 | (0, -630, 1000) |
| 24–27 | o peso leva-o mais 15°; um pé corrige | -105 / 44 | (-340, -420, 1000) |
| 28–43 | a vara fica a prumo e assenta; cabo no chão no 39 | | |

- **Tempo:** 0,55 s cai entre o 17 (0,533) e o 18 (0,567). Dano do 15 ao 20; cancelável do 28.
- No contato: lâmina de y -1190 a -1470, z 1410 a 1610. Esquerda (0, -240, 720), direita (0, -530, 930). No elite, até y -1620.
- **É golpe em área:** apanha de 1,2 a 1,5 m. Um alvo colado a 1,0 m leva o encaixe de ferro; o jogo deve contar os dois.
- **Os companheiros:** nas pontas do arco a lâmina passa a z 1700 ou mais, acima dos crânios parados (~1550). Só à frente ela baixa.
- Os pés não saem do lugar: joelhos a 30°, e é a bacia que gira 60°. O `attack` dá um passo; este não.
- O bico já está virado para o lado certo: a vara tomba no plano da frente, sem rodar na mão.

### `carry-loop`: a laje
A pedra assenta **na capa, atrás do pescoço**, e a cabeça fica do lado de fora. De cima vê-se a laje com uma fila de riscos acesos a sair dela.
| | Valor |
|---|---|
| **Plano de baixo da pedra** | z **1300**, horizontal |
| **Borda da frente da pedra** | y **-170**. A pedra estende-se para trás (+Y). O crânio começa a y ~-270 |
| Apoio | ~360 × 180 de capa, de y -170 a +20; afunda até 8 no junco (até 28 no elite, escondido) |
| Tronco | 35° à frente; bacia 30 mais baixa e 50 para trás |
| Joelhos / pés | até 45° / afastados 460 |
| Cabeça | baixa 15° em relação ao peito, a olhar o chão 2 m à frente; risco todo à vista |
| Mãos | abertas nas coxas, a 40% do fêmur: (±190, -70, 710) |
| **Roçadoura** | **deitada no chão, entre os pés**, ao comprido: lâmina para a frente, ponta a y ~-800, ferro de chapa |

- **A pedra não se mexe:** o ponto de apoio varia no máximo 3 em todo o ciclo. Ele não treme nem arfa; nunca foi fraco.
- **O que se mexe:** do 1 ao 45 o peso passa para o pé direito (bacia 12 para o lado), do 46 ao 90 volta; os painéis abrem 2°; as pontas do linho balançam 5°.
- Entrada e saída com mistura de 0,35 s. O jogo só baixa a pedra depois dela. **Uma pedra visível precisa de quatro ou mais**, um a cada 700 de borda.
- Sem ação de entrar nem de pousar a ferramenta: a mistura basta (decidido pelo Diretor).
- Escala entre 0,94 e 1,06 muda a altura do apoio de 1222 a 1378: **quem carrega usa escala 1,00**, elite incluído.

### Medidas a cumprir
As de [`animacao.md`](animacao.md): pé patina até 1 mm; mão ao cabo até 1,5; vão de junta até 1,5 na cheia e 2,8 na leve; braço à capa 8 ou mais; cabo ou lâmina à capa 12 ou mais; nada dentro do chão além
de 1,5. **Meça as dez ações nas quatro malhas:** a asa e a lâmina grande passam por lugares que a comum não ocupa. Os alvos daqui são ponto de partida; o Animador ajusta com o alcance real do braço.

## 9. O que é novo, por setor
| Setor | Trabalho |
|---|---|
| Modelador | `capa.feixes` com feixes curtos, vãos e camada de asa; remendos; reduzir costelas, coluna, mãos e pés do elite |
| Props | `props.rocadoura` com a lâmina em parâmetro: 340 ou 510 |
| Materiais | sombra debaixo da asa; costura nos remendos; lâmina maior no mesmo bloco. Nenhuma cor nova |
| Animador | três ações, nas quatro malhas |
| Roteirista | nada: o mandador da malta está aprovado |

**Não mexer:** `lacaio-do-ermo.glb`, `.fbx`, `_leve` e `design.json`. As variantes saem em arquivo novo.

## 10. Em dúvida
1. Os números da capa rala supõem que os cinco vãos não deixam ver o úmero cortado da leve. Só o render confirma.
2. O alcance do braço (~530 até a palma) foi somado do modelo pronto; o contato do `attack_wide` usa ~93% dele.
3. A altura da laje (1300) é calculada. O jogo só deve fixar a pedra depois da medida do Animador.
