# Pero Anes, "o Moinha": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: na `death`, a coxa rasga a frente da camisa ao sentar. Corpo, roupa, mangual, texturas, braços e as outras seis ações principais
estão aprovados.

As pontas da touca, que não paravam depois da morte e entravam no rosto, foram refeitas pelo Animador enquanto eu revisava. Esta rodada vale para os
arquivos novos (05:18 de 24/12). Entre os dois, só as pontas da touca mudaram: o resto do corpo está igual, 0,0 mm, nas oito ações.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 913 | 1,606 m | 60 | 4 | 2048 | 4 065 KB | nenhum |
| Leve | 4 983 | 1,606 m | 60 | 4 | 512 | 1 129 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas oito ações, até 0,01 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | velho debulhador que defende o adro; nada de vilão nem de soldado |
| Âncoras no corpo | ✅ | pequeno, curvado, touca branca atada no queixo, camisa larga remendada, alecrim no ombro, mangual |
| Silhueta e leitura a 52° | ✅ | touca clara e o ângulo do mangual, só dele no grupo |
| Costas e perfil | ✅ | corcova, remendos e barra limpos |
| Materiais | ✅ | linho, lã, couro, madeira e pele de velho se distinguem; nada de plástico |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações principais |
| `attack` | ✅ | o pau sobe por cima da cabeça e cai no 17 à altura de um homem de pé, com passo e volta à guarda. Combate, não trabalho |
| `alert` | ✅ | mangual erguido e braço esquerdo aberto barrando a passagem, do 13 ao 23; olhar sempre à frente; muda bem de cima. Cumpre o pedido |
| `hit`, `idle-loop`, `walk-loop`, `run-loop` | ✅ | peso, emendas de 0,0 mm, nada furando |
| `death`, movimento | ✅ | tenta o passo atrás, usa o cabo de bengala, senta, larga, a mão vai ao alecrim, deita. A mais bonita do grupo |
| **`death`, camisa** | ❌ | a coxa sai pela frente da camisa (correção 1) |
| Manchas claras na camisa (`attack` 24, `death` 6) | ✅ | é só luz nas faces das pregas: calça na frente da camisa, 0 cm² nos dois |
| Mangual (pendurado) | ✅ | a prumo parado e andando, cai com peso, não entra no corpo e para com ele (0,0 mm por quadro do 61 ao 80) |
| Pontas da touca (penduradas) | ✅ | a prumo parado e andando, nunca para cima fora da queda; do 75 ao 80 andam até 2,7 mm por quadro. Ver a menor 1 |
| `work-loop` | — | fora desta rodada |

**O que olhei.** Folhas de perto, do quadril para cima, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia;
`idle-loop`, `walk-loop` e `run-loop` na leve; quadros piores do `attack`, `alert`, `hit` e `death` na leve. Mais 12 fotos das mãos e 12 do rosto e da touca a 600 px.
A régua `bracos.py`, lida nos `.glb` entregues, dá os mesmos avisos do `animacao.md`, e nenhum é pose impossível: o ombro a 103° (`death` 20–26) é ele
pendurado no cabo com as duas mãos, e lê-se assim.

### Correções obrigatórias
1. **[Animador] Na `death`, do 17 ao 31, a coxa atravessa a frente da camisa.** Não é a lasca junto da barra: a calça escura abre um buraco no meio do pano claro,
   do lado esquerdo dele, e a barra fica solta por cima do joelho. Vê-se no jogo, a 52°, e de 45°. O `animacao.md` diz "não se vê por fora".

   | Calça na frente da camisa, cm² (pior vista) | 18 | 19 | 20 | 21 | 23 | 25 a 30 |
   |---|---:|---:|---:|---:|---:|---:|
   | Cheia, a 52° | 39 | 93 | 131 | 130 | 53 | 39 a 51 |
   | Leve, a 52° | — | 14 | — | 81 | 81 | 39 a 62 |

   É maior do que as que deixei passar na queda da Maria (81), e aqui é calça escura no meio de pano claro. Nas outras ações é 0.
   → Subir a frente da camisa com a coxa (`sec_camisa_FE` e `FD`) desde o 16, para o pano pousar em cima dela, ou deixar cair entre as pernas antes de
   os joelhos abrirem. Conferir: até 20 cm² em qualquer quadro, de −50° a 50°, a 10° e a 52°, nas duas versões; acertar a frase do `animacao.md`.

### Observações menores (não bloqueiam)
1. **Pontas da touca:** no `attack` 14–18 encostam no queixo (até 16 mm) e na `death` 22–32 e 71–80 entram na manga (até 30). É o que o texto diz; de perto parecem
   pano amassado contra o braço. Pode ficar.
2. **[Animador] `death`, 67 a 80:** três pontos escuros de cerca de 1 cm na dobra da manga esquerda, no corpo já parado. Só de perto.
3. **[Animador] `death`, 40 a 60:** calça na frente da camisa até 78 cm² (56), visto do lado direito dele e de baixo. Se a correção 1 mexer na barra, vale olhar.
4. **Textos atrasados:** `design.json`, linha 285, e `design.md`, linhas 189 a 206 (`attack` de 62 quadros que bate no chão); `pedido.md` ("sete ações"); `modelo.md`, linhas 42 (cor e
   relevo "provisórios") e 68 ("Backface culling ligado"; o material é de duas faces); `props.md`, linha 86 ("Não conferido": a pega e o alecrim estão certos); `materiais.md`,
   linha 43 (tamanhos de antes das ações).

### Para fechar a rodada 2
Correção 1 nos quatro arquivos com ações, `death` nos GIFs, e a frase do `animacao.md`.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

A coxa já não abre buraco na camisa. Comparei os quatro arquivos com os da rodada 1, vértice a vértice: só mudaram `sec_camisa_FE` e `sec_camisa_FD`, na `death`, do 14 ao 37.

### Inspeção do modelo
Sem problemas nas duas versões: 17 913 / 4 983 triângulos, 1,606 m, 60 ossos, 4 influências; `.glb` 4 065 / 1 129 KB. `.glb` e `.fbx` iguais em todas as ações (até 0,01 mm); emendas em 0,00 mm.

### Correção da rodada 1
| Calça à frente da camisa a 52°, cm² (pior vista) | 18 | 19 | 20 | 21 | 23 | 25 | 28 | 31 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cheia, antes | 39 | 93 | 131 | 130 | 53 | 39 a 51 | 39 a 51 | — |
| Cheia, agora | 3 | 2 | 5 | 3 | 10 | 12 | 21 | 14 |
| Leve, agora | 3 | 1 | 1 | 1 | 9 | 10 | 11 | 10 |

**Furo ou sobreposição, a 10°?** Sobreposição. Medi até 51 cm² no 22 (o Animador, 63 no 21), e o número só cresce visto de baixo: de cima, onde o pano pousa na coxa, é quase zero nos mesmos quadros.
Nas imagens de frente e a 45°, a barra assenta sobre as duas coxas, e o que se vê atrás delas é o pano que cai entre as pernas. É o que faz uma camisa larga em quem se agacha. A meta de 20 cm² não
se aplica a essa vista. ✅

### Checklist
| Item | Status | Observação |
|---|---|---|
| Camisa na `death`, 14–37 | ✅ | sobe com as coxas e pousa nelas, nas duas versões |
| Movimento do pano | ✅ | acompanha a descida; até 94 mm num quadro no 26, com o quadril a cair. Não salta |
| Frase do `animacao.md` | ✅ | corrigida |
| O resto | ✅ | sem mudança desde a rodada 1 |

### Observações menores (não bloqueiam)
1. **`death`, 20 a 23, de frente e à altura dele:** o pano da barriga desce abaixo da barra, entre as pernas, e a barra some por trás. O `animacao.md` diz isso. A 52° não se vê.
2. **`death`, 56:** calça à frente da camisa, 49 cm² a 52° e 78 a 10°, a escorregar de lado: igual à rodada 1, em trânsito.
3. **`death`, pose final:** a cabeça fica a uns 10 cm do chão. Comum a vários camponeses.
4. `pedido.md`, linha 8, ainda diz "sete ações".

## Rodada 3 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

Só a `death` mudou. O corpo ficou bem: cabeça, costas, braços e pés pousam de verdade, e a queda convence. Mas a virada para o lado trouxe um defeito novo no pano: o quadril esquerdo
atravessa a camisa e fica assim na pose final.

### Inspeção do modelo
Sem problemas; mesmos triângulos, altura e ossos. Comparei com o commit `652f3e4`, vértice a vértice, `.glb` e `.fbx`, cheia e leve: malha, UV, pesos, texturas e as outras sete ações são idênticos (0,0000 mm).
`.glb` e `.fbx` iguais entre si na `death` (0,01 mm). `pouso.py`: cabeça a 4 mm do chão (5 na leve), mãos 1 e 6, cotovelos 1 e 4 (3 e 15 na leve), bacia 2 (−5).

### Checklist da `death`
| Item | Status | Observação |
|---|---|---|
| Apoio no chão | ✅ | `ver_queda.py`: nada paira |
| Ombro, cotovelo, punho e dedos | ✅ | naturais; os avisos da régua são os do `animacao.md`. O tranco de 40° no braço direito (37) é a mão a soltar o cabo |
| Agachado, 21 a 34 | ✅ | a camisa assenta nas coxas e cai entre as pernas; joelhos abertos de quem desce agarrado a uma bengala |
| Barra da camisa em pé, pose final | ⚠️ | não é o caso do capuz do Afonso: ver abaixo |
| Quadril esquerdo × camisa, do 59 ao fim | ❌ | correção 1 |

**A barra: natural ou casca dura?** Natural, com ressalva. Ele está de lado, e por baixo da camisa há quadril: a barra fica uns 8 cm acima dele, como camisa larga que faz tenda das costelas à anca. O capuz do Afonso estava vazio.
O que dá ar de saco é a aresta reta, sem uma prega a ceder. Melhora sozinha se a correção 1 baixar o pano.

### Correções obrigatórias
1. **[Animador] O quadril esquerdo sai pela camisa.** O pano some por dentro da anca, e um pedaço da barra reaparece sozinho, enrolado na coxa, como um trapo solto com a ponta em pé. Vê-se a 52° de perto, de −30° a 20°,
   nas duas versões; no tamanho do jogo são umas pontas claras junto da coxa. Fica na tela, porque é a pose final, e a queda aprovada antes não tinha isto.

   | Calça à frente da camisa a 52°, cm² (pior vista) | 56 | 66 | 80 |
   |---|---:|---:|---:|
   | Queda anterior, cheia | 49 | 14 | 3 |
   | Queda nova, cheia | 62 | 67 | 57 |
   | Queda nova, leve | 32 | 38 | 34 |

   → Do 56 ao 70, levar a barra do lado esquerdo (`sec_camisa_FE` e `sec_camisa_TE`) para fora da anca, ou subi-la inteira para a cintura, como camisa que arregaçou na queda. O que não pode é metade ficar em cima e metade em baixo.
   Conferir na pose final: até 10 cm² a 52°, de −50° a 50°, nas duas versões; barra contínua, sem pedaço solto na coxa, vista de 0°, 20° e −30°.

### Observações menores (não bloqueiam)
1. **[Animador] `death`, 34, cheia:** até 48 cm² de calça à frente da camisa a 52°, vista de lado (12 de frente); o `animacao.md` promete até 21 do 17 ao 37. À vista é o joelho que sobe. Acertar o texto.
2. **Pose final:** dois talhos escuros pequenos na camisa, perto da barra da frente. São dobras que se cruzam; saem com a correção 1.

### Para fechar a rodada 4
Só a `death`, do 50 ao 80, nas duas versões.

## Rodada 4 — 2026-12-24

**Veredito:** APROVADO

O quadril já não sai pela camisa. Ela arregaça inteira até a cintura, com a barra contínua, e a perna direita desceu e estendeu-se de modo natural. Nada mais mudou no Pero.

### Inspeção do modelo
Sem problemas: 17 913 e 4 983 triângulos, 1,606 m, como antes. `.glb` e `.fbx` iguais entre si, até 0,01 mm. Contra o commit `de42498`, vértice a vértice, `.glb` e `.fbx`, cheia e leve: as outras sete ações são
idênticas; na `death`, nada muda até o 54, e no 55 são 0,6 mm. Do 56 em diante mudam só a perna direita (do joelho ao pé) e os quatro ossos da camisa.
`pouso.py`: cabeça a 4 mm do chão (5 na leve), joelho e pé direitos a 3 e 2 (6 e 4), cotovelos 1 e 4 (3 e 15).

### Correção da rodada 3
| Calça à frente da camisa a 52°, de −50° a 50°, cm² | 56 | 58 | 62 | 66 | 80 |
|---|---:|---:|---:|---:|---:|
| Cheia | 65 | 40 | 17 | 8 | **6** (era 57) |
| Leve | 39 | 28 | 22 | 3 | **1** (era 34) |

✅ Resolvida; a meta era 10. O que resta do 56 ao 62 é a virada, em um quinto de segundo: vê-se a coxa a subir, não um rasgo. Os dois talhos escuros perto da barra (menor 2) também saíram.

### Os pontos do Diretor
| Ponto | Status | Observação |
|---|---|---|
| Perna direita apoiada | ✅ | a 3 mm do chão desde o 67, sobre a esquerda, com os pés separados. Na pose final não é bem uma descida: o joelho e o pé andaram uns 10 cm para os pés e a altura quase não mudou |
| Joelho sem estalo | ✅ | dobra de 56 a 89° e abre até 81°, no máximo 6° por quadro, sem inverter a dobra; para no 69. Antes travava de repente no 68; agora abranda |
| Barra contínua | ✅ | vista de oito lados, nas duas versões, sem pedaço solto na coxa. À frente e atrás há a racha lateral da camisa, que é do modelo |
| Barra 47 mm no chão, no 62 | ✅ | medi 45 e 47. É o pano debaixo do corpo, do 60 ao 63; com chão, de frente e dos dois lados, não se vê. No fim são 8 e 9 |
| Pano na pose final | ✅ | a camisa ainda faz tenda, até uns 11 cm acima da anca, mas pousa na coxa e fecha: lê-se como camisa larga, não como casca |

**O que olhei.** `death` do 50 ao 80 na cheia, a 52° e de frente; joelho direito a 45° e a camisa pelos dois lados na virada; pose final de sete ou oito lados, cheia e leve; o 62 da leve; tamanho do jogo e
`ver_queda.py`. O resto da leve, só por medida.

### Observações menores (não bloqueiam)
1. **Pose final:** o alto da camisa continua numa aresta reta e lisa, sem prega. Só se nota rente ao chão.
