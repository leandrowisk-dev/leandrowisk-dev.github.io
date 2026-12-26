# A gente do mosteiro — Animação

Duas ações por pessoa, a 30 fps, iguais na cheia e na leve (58 ossos). O tempo do quadro q é (q − 1) / 30 s. Nenhuma move a raiz.

| Quem | Ação | Quadros | Segundos | Loop | Momentos (quadro) |
|---|---|---|---|---|---|
| Aldara | `idle-loop` | 121 | 4,00 | sim | confere a mercadoria, do pão ao novelo, 24–46; procura freguês no caminho, de queixo erguido, 62–92 |
| | `talk` | 46 | 1,50 | não | a esquerda larga o tabuleiro no 3; passa aberta sobre o novelo e o pano 9–18; oferece, de palma para cima, 25–31, com o chapéu em baixo; agarra 42 |
| Telo | `idle-loop` | 91 | 3,00 | sim | conta duas casas com o queixo, 17 e 33; estica-se para ver a última 55–69, e conta-a no 61 |
| | `talk` | 45 | 1,47 | não | queixo sobe 1–6; larga a escada 4–5; mão no vale 14–27; volta a agarrar 41 |
| Rui | `idle-loop` | 106 | 3,50 | sim | olha a peça no chão 1–14; ergue a cara e passa o peso para a perna esquerda 14–29; **cara à vista 22–73**, a correr o terreiro; volta à peça 83; carrega no malho 86–92 |
| | `talk` | 43 | 1,40 | não | a esquerda larga o cabo no 4; a direita ergue o malho 3–13; cai 15–20; **bate no 20 = 0,63 s, com o som**; mão aberta 15–29, "espera que o som acabe"; agarra 40 |

`animacoes/`: por pessoa, quatro GIFs, a folha grande e `_parado_alto.png` (os dois extremos do parado, a 42°, de frente, a 45°, de lado e de costas, ampliados 3 vezes).

**Um jeito para cada um.** Nenhum respira; todos passam o peso de uma perna para a outra, com a bacia a inclinar, os ombros a compensar 4 quadros depois e a palha a atrasar-se.
Aldara trabalha: baixa a aba sobre a mercadoria, muda de perna, ergue o queixo e corre o caminho com os olhos.
Telo está preso pelas mãos à escada: a cabeça anda aos saltos, com um toque de queixo por casa, e no fim o corpo todo sai para fora dela; o bico atrasa-se 6 quadros.
Rui descansa em cima do malho: olha a peça, ergue a cara com vagar para ver quem anda no terreiro, volta à peça e assenta o peso no cabo. A cabeça do malho não se mexe do chão.

## Aplicar
```
python3 animacao.py aplicar [aldara telo rui]     # calcula e cola as ações nos .glb da pasta, seja qual for a versão deles
python3 animacao.py fbx     [aldara telo rui]     # refaz os .fbx com as ações, a partir desses .glb
THREE_DIR=<pasta do three> python3 animacao.py imagens [aldara telo rui]    # animacoes/: GIFs e folhas
python3 animacao.py resolver TRAB; python3 animacao.py medir TRAB     # TRAB: pasta de trabalho fora do repositório
```
Correr isto **depois** de cada `modelo.py glb`, que regrava os modelos sem ações. Repetir dá o mesmo ficheiro, byte a byte. `de=PASTA` e `em=PASTA` leem e
gravam noutro lado. `modelo.py fbx` também apaga as ações: use `animacao.py fbx`. Se o esqueleto não for o do lacaio, o comando para.

## No jogo
- `talk` começa e acaba no quadro 1 do `idle-loop`, parado: emende sem mistura. A partir de outro quadro, misture 0,12 a 0,15 s.
- Aldara de frente para a câmera. O gesto do Telo lê-se melhor de frente, de costas e a 45° do lado da escada. A 45° do lado esquerdo dele a mão vem na direção da câmera e encurta; do lado direito, em cheio, a escada tapa-a em parte.
- O gesto do Rui lê-se melhor de frente, de lado, de costas e a 45° do lado do malho. A 45° do lado esquerdo dele a mão encurta contra a palha: evite pôr a câmera aí. O som da pancada entra aos 0,63 s.
- **Godot:** o sufixo `-loop` liga o loop. `anim.play("talk", 0.12)` e `anim.queue("idle-loop")`. Com BoneMap, desligue em *Remove Tracks* os *Unmapped Bones*: sem os
  `sec_*`, a ferramenta e a capa ficam para trás.
- **Unity:** `.fbx` com Rig = Generic, ou Humanoid com os `sec_*` marcados em *Animation > Mask*. *Loop Time* só no `idle-loop`.
- **three.js:** `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "talk")).setLoop(THREE.LoopOnce)`.
- **Mixamo:** ficam os 52 ossos dele. Perdem-se o balanço da capa e do linho e a ferramenta nas mãos.

## Ossos extras
Nenhum novo; hierarquia e pesos em [`modelo.md`](modelo.md) e no [lacaio](../lacaio-do-ermo/animacao.md#ossos-extras).

| Osso | O que leva gravado |
|---|---|
| `sec_arma` | o tabuleiro, a escada ou o malho, com caminho próprio. A mão que segura fica colada a ele; o braço vai atrás |
| `sec_capa_E`, `sec_capa_D` | copiam os braços e atrasam-se quando o corpo muda de perna. No `talk`, o painel do braço que sobe fica até 15° atrás dele (Aldara), e o do lado da escada até 10° (Telo) |
| `sec_capa_T` | atraso de mola; no Telo leva o bico |
| `sec_linho` | cai a prumo, com atraso de mola. No Rui é o avental: desconta a inclinação do tronco e afasta-se dos joelhos na pancada |

O balanço já está gravado: **não precisa de física**. Se quiser mola por cima, só em `sec_capa_T` e `sec_linho`, com os valores do lacaio, e nunca no `sec_linho` do Rui.

## Medidas
Em todos os quadros, em mm, cheia / leve. "45" quer dizer 45 ou mais.

| | Aldara `idle-loop` | Aldara `talk` | Telo `idle-loop` | Telo `talk` |
|---|---|---|---|---|
| Começo e fim contra o parado | 0,000 | 0,000 | 0,000 | 0,000 |
| Pés andam | 0 | 0 | 0 | 0 |
| Palma desliza no objeto | 0 | 0 na direita; a esquerda larga do 3 ao 42 | 0 | 0 na direita; a esquerda larga do 4 ao 41 |
| Dedos entram no objeto, mão direita | 2,4 / 1,9 | 2,4 / 1,9 | 6,1 / 13,9 | 6,1 / 13,9 |
| Dedos entram no objeto, mão esquerda | 0,4 / 1,7 | 0,4 / 1,7 | 1,1 / 12,4 | 1,1 / 13,8 |
| Escada à capa | | | 18,3 / 16,8 | 19,2 / 15,1 |
| Mão esquerda à mercadoria | 25 / 28 | 25 / 28 | | |
| Mão esquerda à correia | 45 | 18,8 / 23,2 | | |
| Mão esquerda à palha | 45 | 21,5 / 26,1 | 36,8 / 30,5 | 27,7 / 29,8 |
| Antebraço esquerdo à correia | 43 / 41 | 10,0 / 9,8 | | |
| Antebraço esquerdo à palha | 20 / 42 | 9,8 / 17,7 | 45 | 15,5 / 33,5 |
| Úmeros à palha | 22 / 45 | 22 / 45 | 18 / 45 | 19 / 45 |
| Correia ou bico à palha | encosta: 1,8 / 1,8 | encosta: 2,4 / 1,8 | 6,8 / 3,2 | 6,8 / 3,2 |

- **Mãos:** o que entra é a pega aprovada na pose parada, nos três (os dedos da leve são blocos); a animação não o aumenta. A correia encostada à palha também vem do modelo.
- **Juntas nos gestos:** Aldara, braço esquerdo até 51° para o lado, punho até 43°, torção do antebraço até 34°. Telo, cotovelo até 75°, punho até 29°, torção até 31°. Rui, cotovelo esquerdo de 42° a 67°, 47° para o lado, punho até 49°, torção até 35°.
- **Sola:** a 0,0 do chão na cheia; na leve, 0,1 no Telo e 1,5 no ar na Aldara e no Rui, porque a sola da leve é mais curta.
- **Tamanho com as ações, em KB, cheia / leve:** Aldara 2 238 / 839, Telo 2 226 / 814, Rui 2 103 / 797.
- **Chão:** o malho cheio do Rui pousa 1,2 abaixo do zero; vem assim da pose do modelo.

| Rui | `idle-loop` | `talk` |
|---|---|---|
| Começo e fim contra o parado; pés andam | 0,000; 0 | 0,000; 0 |
| Palma desliza no cabo | 0 | 0 na direita; a esquerda larga do 4 ao 40 |
| Cabeça do malho no chão | parada nos 106 quadros | parada até ao 3 e do 23 em diante; sobe 95 |
| Dedos entram no cabo, direita; esquerda | 4,4 / 13,2; 5,6 / 13,2 | os mesmos |
| Avental ao antebraço esquerdo | 18,1 / 19,2 | 18,7 / 21,4 |
| Avental às pernas (o menor é na pancada) | 45 | 11,1 / 19,3 |
| Avental às mãos | 26,7 / 23,8 | 33,9 / 33,6 |
| Cinta ao antebraço esquerdo; direito | 23,5 / 27,1; 28,1 / 26,3 | 22,5 / 30,4; 30,1 / 28,8 |
| Pala ao crânio | 28,7 / 27,2 | 35,0 / 33,8 |
| Pala ao corpo; franja ao corpo | 10,1 / 21,8; 34,0 / 35,5 | 7,3 / 21,8; 7,7 / 10,2 |
| Cabo ao avental | 45 | 35,6 / 39,3 |
| Ferro às pernas | 55,8 / 58,5 | 45 |

Na tela do jogo (42°, 11 mm por pixel), quanto cada parte se afasta do quadro 1, em px, entre os quatro lados:

| | `idle-loop` | `talk` |
|---|---|---|
| Aldara | aba 7,2 a 8,4; crânio 4,7 a 6,4; palha 3 | mão esquerda 20 a 29; aba 10 a 15; tabuleiro 4 a 6 |
| Telo | capuz 6,6 a 8,3; bico 4,7 a 5,2; palha 6 | mão esquerda 38 a 76 |
| Rui | crânio 8,3 a 11,6; palha 1,5 a 3 | mão esquerda 24 a 58; malho e mão direita 4,5 a 8,3; crânio 6 a 12 |

O crânio do Rui passa dos 5 a 8 px pedidos: para a cara se ver a 42°, tem de rodar cerca de 37°.

## O que mudou do design
O Diretor autorizou passar os ângulos do `design.md` no parado e refazer o gesto da Aldara, porque a 14 m não se viam.

| Pedido | Ficou | Porquê |
|---|---|---|
| Parado da Aldara: cabeça 5° para cada lado, tabuleiro desce 4 | cabeça 10° à direita e 20° à esquerda, desce cerca de 13° e ergue-se 5°; 24 de peso para cada perna; o tabuleiro vai com o corpo (13 para os lados, 9 na altura) | ler-se a 14 m |
| Parado do Telo: cabeça 6° para dentro | 15° e 7° para dentro; depois a bacia sai 33 e o tronco inclina 5° e roda 6° para fora | idem |
| Parado do Rui: bacia passa 5, cabeça desce 3° e nunca larga a peça | a cara ergue-se e fica à vista em 47% do ciclo; 19 de peso para a perna esquerda e 24 para a do malho | de frente, a 42°, só se via o topo do crânio |
| Gesto do Rui: as duas mãos erguem o malho 180 e ele ouve, imóvel, a olhar para a peça | a esquerda larga o cabo e pede que esperem, com a cara erguida; a direita ergue o malho 95 | a pancada sozinha não se lia a 14 m; com uma mão, 95 é o que o braço ergue sem esticar |
| Gesto da Aldara: as duas mãos empurram o tabuleiro 130, em 40 quadros | a esquerda larga-o e oferece; ele avança 55, só com a direita e a correia; 46 quadros | o empurrão não se lia |
| Mão do Telo em (475, -405, 1215), palma para baixo | (545, -395, 1236), dedos para fora e o polegar 62° acima | com os dedos para a frente, a mão parecia pendurada do punho. Continua abaixo de 1260 |
| Braço até 50° | 54° no Telo e 51° na Aldara, medidos para o lado | pela mesma razão |
| Passa em (150, -430, 1060) | (160, -445, 1050) | o antebraço roçava na palha |
| Tronco do Telo desenrola para 5° | 8°, e a bacia vai 24 para o lado do vale | afasta a capa da escada |
