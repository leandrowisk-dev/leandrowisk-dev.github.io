# Gigante do Ossário: boneco de volumes

Prova feita com a câmera do jogo (42°, lente de 32°, 14 m, 11 mm por pixel). Tudo sai de `blockout.py`.

| Imagem | O que é |
|---|---|
| `blockout.jpg` | folha de prova: o desenho à letra (partes 1 a 5) e a proposta do Modelador (6 e 7) |
| `conceito.png` | o desenho aprovado, em imagem bonita |
| `conceito_proposta.png` | a mesma imagem com os ajustes da proposta, para escolher |

## Resposta curta
**Parado, o desenho à letra parece uma porta, ou uma mesa de pedra com pés de raiz. Não parece criatura.** Pilares a prumo, pés iguais, viga reta: nada diz para onde ele olha nem que tem peso.
Só vira criatura quando se mexe: no pé no alto do `stomp-loop` lê bem. A ideia é boa e única; a pose e a testa é que falham.
**Recomendo seguir com a proposta**, não com as medidas do design.

## O que funciona a 42°
- **Tamanho.** 271 × 303 px de frente; o Venâncio tem cerca de 123. Manda na cena.
- **O vão de frente e de costas:** 108 px de largo. Vê-se até no contorno a 64 px por homem. A ±45° ainda se vê, mas estreito.
- **A cobertura de ossos compridos.** É o que melhor se lê: cada osso tem uns 40 px. É ela que diz "ossos".
- **Os pés em raios**, desde que os ossos saiam 10 cm para fora da terra.
- **Claro em cima, escuro em baixo**, e o nascer do chão (`spawn`).
- O Venâncio, com o báculo, cabe parado no vão.

## O que não funciona
| Problema | Medida |
|---|---|
| **O nicho quase não se vê.** Fica fundo e virado para baixo, e a câmera está em cima | 144 px de luz de frente (24 × 6), **2 px a 45°**, nada de lado |
| **Os crânios viram uma fila de bolas.** A verga pende para a frente e a câmera só vê os cocurutos | olhos escondidos em quase todas as vistas |
| **36 ossos não cobrem a verga.** Fica careca, com o miolo à vista | a olho, falta metade |
| **A frente e as costas da verga são tábuas escuras** | 35% do que se vê dele é `miolo` de frente; 43% de costas |
| **O monte da `death` não cabe no tamanho pedido.** Os blocos são rígidos e têm 0,64 a 1,00 m de grosso | pedido 2,6 × 1,6 × 0,55; arrumado à mão, deu 3,8 × 2,2 × 1,0 acima do chão |

## Os riscos do design
| Risco | O que se viu | Recomendação |
|---|---|---|
| **De lado perde o vão** | Pior do que o papel dizia. Entre 60° e 120°, dos dois lados, o vão tem cerca de 20 px ou menos: um terço das direções. **O passo não o reabre:** os pés separam-se, mas só abaixo do joelho | Não tentar salvar o vão de lado: dar-lhe um perfil bom (corcunda, testa à frente, perna dobrada). No jogo, manter o pedido de não parar de lado; a folga tem de ser **30°**, não 25° |
| **Tapa quem está atrás** | Um homem atrás do pilar some logo. Atrás do vão: 42% tapado a 1,5 m, 67% a 2 m, **98% a 3 m**. A viga tapa, e o vão não ajuda aí. A proposta não resolve: 75%, 100% e 77% | É do jogo: gigante pontilhado, a uns 40%, quando houver alguém entre 0,5 e 3,5 m atrás dele, ou contorno de quem está tapado |
| **Anca** | A 25°, a coxa de 0,64 chega a y 0,412; a parede por dentro está a 0,36 (0,41 se tiver só 40 mm de grosso). Ou atravessa, ou raspa. De lado não há parede nenhuma: a viga acaba onde o pilar acaba | Coxa de **0,58** acima de z 2,20; parede da verga por dentro a **y 0,42**; verga **2,64** de largo. Folga de 35 mm a 25°. Se faltar, coxa a 20° e balanço de 10° dão os mesmos 0,40 m de pé |
| **Batentes** | **Não cabem.** Um rebaixo de 60 mm num pilar redondo dá face plana de 0,37 m; a folha tem 0,54. Sobram 85 mm de cada lado. No jogo parecem degraus soltos | **Tirar do primeiro modelo**: só servem às variações, que ficaram para depois. Manter os quatro ossos no esqueleto. Quando voltarem, pilar com face de dentro plana (rebaixo de 150 mm) |
| **Crânios repetidos** | A esta distância (13 × 15 px) ninguém nota que são iguais; nota que estão espaçados e alinhados como contas | Dois modelos chegam. Mais juntos, de 226 para **177 mm**; cada um virado até 14° e a altura variando 10 mm |

## A proposta, com medidas
Os 20 ossos e as ações são os mesmos. Muda a forma da verga e a pose parada.

| O quê | Design | Proposta |
|---|---|---|
| **Pose parada** | pilares a prumo, pés lado a lado | pernas em A (6° cada), pé esquerdo **0,68 m** à frente, joelhos dobrados 11° e 16°, verga 4° para a frente. Pés em x ±1,2 |
| **Testa** | frente reta, a pender | faixa de crânios **inclinada 33° para cima**, virada para a câmera |
| **Verga vista de cima** | reta | o meio avança **0,30 m** sobre as pontas, como uma testa |
| **Perfil da verga** | tábua | **corcunda**: 3,60 no meio, 3,25 nas pontas, 3,00 no canto por acabar |
| **Nicho** | 0,24 × 0,26, quadrado, aceso no fundo | 0,24 × 0,28, **alto redondo** (o lugar de um crânio), aceso no fundo **e no chão** dele |
| **Cobertura** | 36 ossos | **72**, em três filas; a de trás passa o cume, como crina |
| **Crânios na frente** | 10 | 12 |
| **Faixa por baixo dos crânios e costas** | miolo nu; 16 topos | fiadas de topos de osso, pintadas (geometria só na beira) |
| **Pés** | redondos, 0,95 | 0,95 × 1,13, mais compridos para a frente |
| **Queda** | monte de 0,55 | afundar 0,35 m na terra logo no baque, e aceitar 3,4 × 2,0 × 0,7 |

**O que se ganha:** nicho de 144 para 478 px de frente, e **de 2 para 170 a 45°**; vão de 108 para 132 px; 52% mais osso claro de frente. De lado, 172 px de largo em vez de 117, com frente e costas diferentes.
**O que não se resolve:** de lado continua sem vão, e de um dos lados (315°) o vão até fica mais estreito, 35 px em vez de 52. A folga por cima do báculo do Venâncio cai de 0,35 para uns 0,20 m. De frente exata ainda lembra um pórtico.
**Conta de triângulos (estimada):** cheia 22 760 + 2 160 (ossos) + 560 (crânios) - 2 400 (batentes) = **cerca de 23 100**, de 25 000. Leve: cerca de 7 700, de 10 900.

## O que este boneco não prova
- As poses são paradas, uma por ação. Não há animação, nem medida de blocos a atravessar-se.
- Na folha, a proposta só foi vista parada e em contorno; o pé no alto e o passo dela só em contorno.
- Os crânios e fêmures dos conceitos são os do Lacaio, do próprio estúdio. Os topos à volta dos pilares são geometria só para a imagem; no jogo serão pintados.
- No `conceito.png` a cobertura tem uns 100 ossos, a frente está cheia de topos e a cor varia de osso para osso: com os 36 do design ficava careca.

## Decidido pelo Diretor (2026-12-26)
1. **Segue a proposta.** O Designer passa as medidas para o `design.md`.
2. **Batentes fora do primeiro modelo**; os quatro ossos ficam no esqueleto.
3. Pedido ao Estúdio de Jogos: gigante pontilhado com alguém entre 0,5 e 3,5 m atrás dele, e folga de 30° de lado ao pisar.
