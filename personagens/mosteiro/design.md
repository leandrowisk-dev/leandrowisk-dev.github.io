# A gente do mosteiro — Design

Medidas em milímetros, no espaço do **modelo pronto** do lacaio ([`modelo.md`](../lacaio-do-ermo/modelo.md), `capa.py`, `cranio.py`), em T-pose com os painéis da capa baixos. Esquerda e direita são as deles. Frente = -Y, esquerda = +X, chão em z 0.
Poses, pixels e triângulos são **calculados**; nada foi renderizado. Dados para máquina: [`design.json`](design.json).

## Conceito visual
**Um corpo só, três pesos diferentes em cima dele.** Aldara é um círculo com um retângulo à frente; Rui é um quadrado escuro; Telo é uma gota com uma linha alta ao lado. A palha, o linho e o remendo continuam à vista nos três: foram enterrados pela mesma mão.

## 1. Peças novas
| Quem | Peças | Osso | Triângulos, cheia / leve |
|---|---|---|---|
| **Aldara** | véu | `Head`, barra com `sec_capa` | 900 / 240 |
| | chapéu | `Head` | 760 / 220 |
| | tabuleiro, com correia e três mercadorias | `sec_arma`; correia sobe para `sec_capa` | 1 100 / 270 |
| **Rui** | avental de ombros quadrados | `sec_capa`, `sec_capa_E/D/T`, `sec_linho` | 2 200 / 640 |
| | malho do badalo | `sec_arma` | 900 / 220 |
| **Telo** | capuz de bico | `Head`, `sec_capa`, `sec_capa_T` | 1 500 / 420 |
| | escada | `sec_arma` | 900 / 170 |

**Nenhum osso novo:** os mesmos 58. **Aldara não leva saia:** véu, chapéu e tabuleiro bastam.

### Conta por pessoa
Base: a malha `comum` sem a roçadoura, **11 070 / 3 698**.
| | Sai da base | Entra | **Total, cheia / leve** |
|---|---|---|---|
| Aldara | crânio debaixo do véu, 400 / 140 | 2 760 / 730 | **13 430 / 4 288** |
| Rui | camada de cima da capa, metade da de baixo, pontas do linho: 2 858 / 956 | 3 100 / 860 | **11 312 / 3 602** |
| Telo | crânio debaixo do capuz, 400 / 140 | 2 400 / 590 | **13 070 / 4 148** |

Teto: 14 000 na cheia, 4 999 na leve. Ao cortar o crânio, deixe 15 para dentro da borda do pano.

## 2. Corpo, atlas e órbitas
### Tirar o risco sem material extra
O risco é só pintura: sai da imagem, e o material continua um. Em `pintura.cranio()`, com uma opção `risco=False`:
1. **Pule a parte do risco** (de `risco_sdf` à cor `tinta_verde`): `tinta` e `luz` passam a zero. Isso limpa cor, rugosidade, relevo e emissão, e as suturas, já pintadas por baixo, aparecem inteiras.
2. **Não mexa na parte das órbitas**, que vem antes: Ø 16, 35%.
3. **A força da emissão no material fica em 1,0**, a do lacaio (0,6 com ACES). Baixá-la apagaria as órbitas.

**Teste:** no mapa de emissão só há dois pontos acesos. Nenhuma outra cor verde-água em lugar nenhum.

### Um atlas para os três
O bloco da roçadoura (x 768, y 0, 256 × 492, em 1024) fica livre. As sete peças cabem ali a ~0,13 px/mm na leve, com metades espelhadas e madeira repetida: perto de um ponto de textura por ponto de tela. Nada que já existe muda de lugar.
- **Uma malha, um material, um atlas de 512 por pessoa** (1024 na cheia), e a imagem é **a mesma** nas três. O jogo pode carregá-la uma vez só.
- Tudo opaco, uma face só, sem `doubleSided`. Chapéu, véu, capuz e avental precisam de avesso na malha.
- Leve estimada em ~1,1 MB por pessoa, com as duas ações.

## 3. Contorno na câmera
Câmera a 42°, sem perspectiva. `A` = 11 mm por pixel, o jogo. `B` = lacaio com 64 px de altura, 19,5 mm por pixel, o teste de longe. Lado = visto pela direita deles.

| | Frente | Lado | Costas | Altura total, A / B |
|---|---|---|---|---|
| **Aldara** | aba escura de 36 × 17 px sobre o disco claro de 60; embaixo, tabuleiro de 47 × 20 (`B`: 21, 34 e 27 de largura) | o tabuleiro sai 27 px para a frente do disco (`B` 15): **um balcão** | aba escura, faixa branca de 20 × 9 e **dois cantos de madeira**, de ~6 × 16, por cima dos ombros | 121 / 68 px |
| **Rui** | **retângulo escuro de 63 × 44**, crânio claro de 13 no meio, aba de couro de 34 × 51 e, no chão, bola de ferro de 10 (`B`: 35 × 25, 7, 19 × 29, 6) | bloco de 45 px; a cabeça do malho é uma barra de 25 no chão, à frente (`B` 26 e 14) | quadrado sem abertura, com franja clara de 4 a 6 px, e pernas de osso; sem aba | 110 / 62 px |
| **Telo** | capuz escuro de 15 no disco claro; **escada de 22 px de largura**, que passa 16 acima da cabeça (`B`: 8, 13, 9) | escada de 16 px de largura à frente dele; bico em curva nas costas (`B` 9) | **gota**: bico de 39 px de comprimento, de 12 a 3 de largura; a escada passa 45 acima da cabeça (`B` 22 e 25) | 138 / 78 px |

**Uma pergunta basta:** tem quadrado escuro? Rui. Tem escada? Telo. Tem tabuleiro? Aldara. Tem risco? Vai lutar.

| Quem poderia confundir | O que separa |
|---|---|
| Lacaios de combate | disco nu com risco aceso e lâmina na diagonal; aqui não há risco nem lâmina, e nenhum dos três tem o alto do disco vazio |
| Elite, de 920 de largura | palha clara em asa redonda; o Rui é couro escuro, reto, de 690 |
| Venâncio: capuz **cinza-claro, redondo**, saia até o chão, cajado com crânio aceso | Telo: capuz **escuro, com bico**, sobre disco claro, pernas de osso, e uma escada de degraus vazados em vez de uma vara |
| Soeiro: chapéu escuro Ø 380 sobre um ombro de couro, vara com pano | Aldara: aba parecida, mas com véu branco, disco inteiro e tabuleiro. **O chapéu sozinho não os separa** |
| Afonso: capuz de burel claro e capa igual, rosto de pele | burel escuro só na cabeça, palha embaixo |
| Domingos: couro com camisa clara, touca, duas pernas vestidas | crânio nu, ombros de 690, malho no chão |

**Valores** (luminância linear; chão 0,03 a 0,05): véu 0,57; osso 0,52; junco 0,26; pão 0,20; madeira clara 0,15; pano 0,13; couro 0,07; burel 0,05; feltro 0,04.
O couro é quase da cor do chão: quem o recorta são a beirada clara, os ombros gastos e a franja de palha.

## 4. Aldara Tourém, "a Troca"
### Véu
- Linho branco, 2,5 de espessura, 5 acima do crânio. Rosto à vista numa abertura oval: testa em z 1552, lados em x ±74, fecho sob o queixo em z 1398, com um nó chato de 30 × 20.
- Cai atrás até **z 1335**, raio 130 nas costas e 110 dos lados, **por fora** da volta de linho, com folga de 12. Quatro pregas largas nascem na têmpora e atrás da orelha.
- Pesos: `Head` até z 1420; dali à barra passa a metade `Head`, metade `sec_capa`.
- `veu` #CFC7B4, prega #9E9684, borda #DED7C6. Rugosidade 0,92. Limpo.

### Chapéu
- Feltro de 5, oval de **400 de lado por 380 de fundo**. Aba de 75 na frente, 125 dos lados, 115 atrás; copa redonda e baixa, de 85. Base na cabeça em z 1560; meio em y -36.
- **Tombado 8° para trás.** Com a cabeça erguida, a aba da frente fica fora da linha de visão e as órbitas aparecem de frente a 42°.
- `feltro` #3A3536, aresta da aba #6A625A em 10 de largura (a linha que o recorta), vale #242122. Rugosidade 0,96. Sem fita, sem fivela, sem corte na aba (é do Soeiro).

### Tabuleiro
| Parte | Medida |
|---|---|
| **Caixa** | 520 × 320, borda de 45 de alto e 12 de grosso; x ±260, y -215 a -535, **z 945 a 990** |
| **Correia** | couro da cor da madeira, 45 × 4: (±200, -222, 990) → (±170, -186, 1150) → (±135, -150, 1302) → (±95, -45, 1388), e **acaba escondida sob a barra do véu**. 8 acima da crista da palha |
| **Pão** | redondo, Ø 170 × 80, à direita dela, com um só corte reto na crosta |
| **Rolo de pano** | Ø 75 × 230, no meio, deitado para a frente |
| **Novelo** | corda de palha, Ø 120 × 90, à esquerda |

- As mercadorias ficam em **y menor que -270**, para não tocar a beirada da capa, e ocupam no máximo metade da caixa: tem de se ver a madeira.
- `madeira_clara` #7D674B, veio #54442F, aresta #97805F; `pao` #A8703F, crosta clara #C08B55; `pano_azul` #5F6375 (azul acinzentado, longe do verde-água); novelo em `junco`.
- A caixa é modelada já na cintura, presa a `sec_arma`. O osso anima com o giro que a põe ali: assim a correia mistura dois movimentos quase iguais e não torce. Correia: `sec_arma` até z 1050, `sec_capa` de z 1250 para cima.
- Não incluir: moeda, bolsa, balança, chave, cruz ou outra marca no pão.

### Parada
Ereta, tronco 2° à frente, cabeça **10° para cima**, pés juntos (160 entre tornozelos), joelhos a 5°. Palmas nas bordas do lado: **(±262, -330, 985)**, a ~445 do ombro. Os antebraços saem ~45 abaixo da beirada da capa.

### Ações
| | Quadros a 30/s | O que acontece |
|---|---|---|
| `idle-loop` | 121 = 4,0 s | a cabeça vira 5° para cada lado (31 e 91), volta sempre à frente; a capa abre 1 a 2°; o tabuleiro desce 4 e sobe |
| **`talk`** | **40 = 1,3 s** | **4–14:** o tabuleiro avança **130** e a borda da frente baixa 6°; o tronco vai a 8°. **8–15:** a cabeça desce 14°, uma vez. **15–24:** sobe. **20–36:** tudo volta. **40** = quadro 1 do parado |

Na tela: o tabuleiro anda 8 px de frente e 12 de lado, e a aba, de frente, fica 7 px mais alta. Um palmo inteiro (200) deixaria as mãos a ~600 do ombro, e o braço chega a 522: são 130 do braço mais o corpo.

## 5. Rui Fragoso, "o Bigorna"
### O avental e a capa (aviso do roteiro, resolvido)
**O avental cobre tudo o que a capa cobria, e a palha escondida sai da malha.** Por cima da capa inteira ele teria de ser ainda maior e as duas camadas brigariam a cada movimento. Fica a história: por baixo do couro aparece **uma franja de palha**, atrás e dos lados.
- **Sai:** a camada de cima inteira; a de baixo acima de s 300 e na frente, até 55° de cada lado; as duas pontas do linho.
- **Fica:** a gola, a volta, o nó e o forro do linho. O couro nasce na curva da gola da capa, por baixo da volta: o anel escuro do pescoço é igual ao dos outros.

### Avental: uma peça só
| Parte | Forma |
|---|---|
| **Pala** | tampo quase plano: z 1385 na gola, 1350 em x ±166, **1335 na quina, em x ±322**. Planta de retângulo de cantos curtos (raio 45) |
| **Queda** | quina de raio 25 e pano a prumo até **z 1135**. Na barra: **690 de largura**, 215 à frente, 285 atrás |
| **Aba da frente** | sai de trás da pala em y -160; meia largura de 150 em z 1135, **110 em z 950 (cintura cavada, passagem dos antebraços)** e 185 na barra, em **z 380** |
| **Espessura** | 4, com aresta de faca de 14, clara; barra da pala com duas mordidas de fogo de 15, atrás |

- **Pesos:** tampo até a quina, `sec_capa`, rígido: o quadrado não se deforma. Queda: 60% do painel (`E`, `D` ou `T`), 40% `sec_capa`. Aba: `sec_capa` até z 1180; de z 1080 para baixo, só **`sec_linho`**, livre sem as pontas.
- **`sec_linho` gira -14°** no parado: desfaz a inclinação do peito e a aba cai a prumo, em y ~-200, a 50 ou mais dos joelhos.
- `couro` #62432E, gasto #85603F no alto dos ombros e nas quinas, vale #3A271B, aresta cortada #A07E58. Rugosidade 0,62; gasto 0,44. Sem cravo, sem fivela, sem ferradura (é do Domingos).
- Nas costas é fechado só até a barra da pala. Nada de tira até o chão: pareceria escapulário.

### Malho do badalo
| Parte | Medida |
|---|---|
| **Cabo** | 1000 do centro da cabeça à ponta; Ø 34; `madeira` #6B5A47, pega #7F6C55 |
| **Bojo** | esfera achatada de Ø 110, de um lado do cabo |
| **Haste do badalo** | do outro lado, afina de Ø 60 a **Ø 42**, com a argola de pendurar **cortada**: um toco em U de 20. É a prova de perto |
| **Comprimento da cabeça** | **270**, atravessada no cabo; cunha de madeira no olho |

`ferro` #8A8C90; no bojo, um disco polido de Ø 45, #A9ABAE, onde bateu no bronze por quarenta anos. Rugosidade 0,38; disco 0,20. Peso, só para o movimento: ~7 kg.

### Parado
A pose do lacaio: tronco 14° à frente, joelhos a 26°, pés a **480**, cotovelos 15 a 20° para fora. Cabeça 25° para a direita e baixa: olha o bojo.
| Ponto | Posição |
|---|---|
| Centro da cabeça do malho, no chão | (-340, -340, 58), eixo ao longo de Y, **bojo para a frente** |
| Palma direita, a 800 da cabeça | (-82, -303, 814), a ~510 do ombro |
| Palma esquerda, a 905 | (-49, -298, 914), a ~466 |
| Ponta do cabo | (-18, -294, 1003), ~65 abaixo da barra da pala |

### Ações
| | Quadros | O que acontece |
|---|---|---|
| `idle-loop` | 106 = 3,5 s | o malho não sai do chão; a bacia passa 5 para um lado e volta; a cabeça desce 3° e sobe; a aba balança 1° |
| **`talk`** | **43 = 1,4 s** | **1–13:** ergue o malho **180**, a prumo; o tronco sobe de 14° para 8° e os joelhos de 26° para 18°. **13–15:** segura. **15–20:** cai. **20 (0,63 s): bate, com o som.** **21–23:** salta 12. **23–36:** imóvel, a ouvir. **36–43:** assenta no quadro 1 do parado |

Na tela: a cabeça do malho sobe 12 px e bate. No alto, cotovelo a ~100° e ponta do cabo a z ~1183, à frente da pala: **meça ali**. A aba atrasa 3 quadros e balança 5°.

## 6. Telo Alvão, "o Escada"
### Capuz de bico
- Lã grossa de 5, 8 acima do crânio: 165 de largura, topo em z 1634. Sai da mesma calota do véu da Aldara. Abertura oval do rosto, com rolo de 10; testa em z 1550. **Sem bico na testa, sem costura no meio, sem ponta para cima.** Embaixo, fecha em volta do linho em z 1375, raio 110; o nó fica à vista.
- **O bico nasce na nuca, já caindo**, e segue a palha: (0, 58, 1560) → (0, 112, 1455) → (0, 185, 1345) → (0, 262, 1175) → (0, 293, 1060) → ponta **(0, 305, 985)**.
- Largura 130 na raiz, 85 no ombro, 60 no meio e ponta redonda de 28; oval, com 60% da largura em fundo. Folga de 18 à palha lisa: passa por cima das cordas.
- Pesos: `Head` até z 1455; `sec_capa` em volta de z 1385; de z 1330 para baixo, **`sec_capa_T`**. O bico anda com as costas da capa e por isso não a fura.
- `burel` #4F3A2A, crista #6E543E, vale #2D2018. Rugosidade 0,96. Forro escuro da mesma cor, sem preto: a boca preta é do Venâncio.
- **As pontas do linho ficam com metade do comprimento** (encolhidas a partir do nó, até z ~1130; a UV não muda): o antebraço esquerdo passa por ali.

### Escada
- **2050** de altura, **300** de largura; dois montantes de 42 × 28 e **seis degraus** Ø 28, em z 190, 500, 810, 1120, 1430 e 1740.
- **Remendo:** no degrau de z 1430, corda de palha em volta, 110 de comprimento e Ø 44. Fica à altura da cabeça, onde a câmera o vê: 10 px. É o único enfeite.
- `madeira_clara`, a do tabuleiro; corda em `junco`. Vão entre degraus aberto de verdade: é o que a separa do cajado.
- Em T-pose, deitada ao longo de Y à altura da mão direita, como a roçadoura.

### Parado
Pernas quase retas (8°), pés a 240, tronco 6° à frente e **20° virado para a direita**, para a escada; cabeça de volta para fora, 35° em relação ao peito, o limite medido.
| Ponto | Posição |
|---|---|
| Montante de dentro, na altura das mãos | (-170, -320); pé em (-170, -371, 0) e topo em (-170, -264, 2050) |
| Montante de fora | 258 ao lado, girado 35° para trás: (-382, -173). Assim ela tem largura de frente **e** de lado |
| Palma direita / esquerda | (-170, -320, 930), a ~508 do ombro / (-170, -320, 1030), a ~479 |

**Diferença do roteiro:** a escada fica em pé, com 3° para ele, e **não encosta no ombro**. Encostada, atravessaria a beirada da capa, que ali sai mais que o ombro. A 42° parece apoiada.

### O gesto e a altura da mão
**A mão não vai à testa. Aponta o vale, aberta, à altura do peito: palma em (475, -405, 1215), e nunca acima de z 1260.**
- **Por que fura:** a capa acaba quase no cotovelo. Para chegar à testa, o cotovelo dobra uns 125°, e o antebraço volta por dentro da palha que subiu com o braço. O lacaio usa até ~100°.
- **Limites:** braço até 50° da vertical, cotovelo até 55°. O antebraço sai sempre para a frente da beirada.
- O gesto continua dele: o queixo sobe primeiro, a mão vai depois, palma para baixo e dedos juntos, como quem mostra uma casa.
- **A cabeça já está no limite de 35° sobre o peito.** Só vira mais para fora porque o tronco desenrola, no mesmo passo: nunca antes dele.

### Ações
| | Quadros | O que acontece |
|---|---|---|
| `idle-loop` | 91 = 3,0 s | a cabeça corre 6° para dentro e volta para fora, a contar casas; o bico atrasa 6 quadros, ±3°; a escada não se mexe |
| **`talk`** | **45 = 1,47 s** | **1–6:** o queixo sobe 8°. **1–12:** o tronco desenrola de 20° para 5° e leva a cabeça 15° para fora. **3–14:** a esquerda larga a escada, passa em (150, -430, 1060) e abre para o vale. **14–27:** segura. **27–41:** a mão volta. **45** = quadro 1 do parado |

Na tela: a mão anda ~60 px e sai 13 além do disco, de frente. A direita não larga o montante e a escada não gira.

## 7. Paleta
As cores do corpo são as do lacaio e não mudam: `junco` #928C78, `osso` #CBBE9C, `cinza_mortalha` #66635E, `tinta_preta` #1F1E24, `olhos` #3DFFC4.
| Chave | Hex | Quem | Uso |
|---|---|---|---|
| `veu` | #CFC7B4 | Aldara | véu, a peça mais clara do grupo |
| `feltro` | #3A3536 | Aldara | chapéu |
| `madeira_clara` | #7D674B | Aldara, Telo | tabuleiro e correia; escada |
| `pao` | #A8703F | Aldara | pão |
| `pano_azul` | #5F6375 | Aldara | rolo de pano |
| `couro` | #62432E | Rui | avental |
| `madeira` | #6B5A47 | Rui | cabo do malho, a cor do cabo do lacaio |
| `ferro` | #8A8C90 | Rui | cabeça do malho |
| `burel` | #4F3A2A | Telo | capuz de bico |

`espectral`, o risco, não existe aqui.

## 8. Âncoras do roteiro → solução visual
| Âncora ou aviso | Solução |
|---|---|
| Um corpo só, com capa, linho e remendo | mesma malha, sem mexer em proporção; no Rui, a palha vira franja |
| Nenhum risco, só órbitas | apagado na pintura; força da luz igual |
| Aba escura sobre véu, tabuleiro à frente | 400 × 380 sobre branco; caixa de 520 × 320 |
| Ombros quadrados e badalo | pala de 690 com quina a z 1335; bojo de 110, argola cortada |
| Capuz de bico e escada | bico de ~600 pela palha; escada girada 35°, remendo a z 1430 |
| Ela olha para quem chega, ele para a peça, o outro para o vale | cabeça 10° para cima; 25° para a direita e baixa; 35° para fora |
| Avental por cima da capa | substitui a capa escondida |
| Gesto do Telo | palma a z 1215, sem pala na testa |
| Chapéu da Aldara e do Soeiro | véu, disco e tabuleiro; nunca o chapéu só |
| Saia | não |

**Época** (busca rápida, não estudo): chapéu por cima do véu aparece em [marfins franceses de 1320](https://rosaliegilbert.com/hatsandhennins.html), em mulher nobre; capuz com cauda comprida é [de meados do século XIV em diante](https://en.wikipedia.org/wiki/Liripipe). Não achei fonte para a mulher de feira nem para esta serra: segue como plausível.

## 9. Notas para os setores
**Essencial, nesta ordem:** o quadrado do Rui com a beirada clara; o tabuleiro separado do disco; a escada vazada; o bico escuro na palha; o véu branco debaixo da aba.
**Pode simplificar:** avesso, dentro da copa, fundo do tabuleiro, cunha do malho.
**Medir (cheia e leve, todos os quadros):**
| Medida | Alvo |
|---|---|
| Braço à capa ou ao couro; ferramenta à capa | 8; 12 ou mais |
| Mão ao objeto; pé patina | até 1,5; até 1 |
| Véu e capuz ao linho e à palha, com a cabeça nos limites da ação | 4 ou mais |
| Antebraços do Rui à aba | 15 ou mais |
| Antebraço esquerdo do Telo ao linho e ao V | 10 ou mais |
| Correia da Aldara à palha e ao antebraço | 4; 8 ou mais |

**Prova de contorno:** a 42°, `A` e `B`, frente, lado e costas, em cinza, os três ao lado de um lacaio comum, do Venâncio e do Soeiro.
**No jogo:** os ciclos têm durações diferentes para não mexerem juntos. O `talk` parte do quadro 1 do parado; de outro quadro, misture 0,12 a 0,15 s. Vire Aldara para a câmera. Rui e Telo ficam de costas um para o outro, ambos a 3/4.
**Se a pala do Rui sumir no chão do pátio:** alargue a beirada clara para 20. Não clareie o couro todo.
