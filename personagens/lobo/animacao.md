# Lobo ibérico: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (esqueleto canino, 30 ossos, sem ossos novos).
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar: a raiz não anda.
Só entraram as ações. Nos dois `.glb`, o bloco do modelo (malha, UV, pesos, ossos, imagens) é igual byte a byte ao de antes; nos dois `.fbx`, a malha importada também dá diferença zero.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–90 | 2,97 | sim | 0 | respira, passa o peso de um lado para o outro (±15 mm) e olha para os dois lados; uma orelha vira no 30 e a outra no 49; cheira do 58 ao 72; a cauda balança |
| `walk-loop` | 1–17 | 0,53 | sim | **2,4 m/s** | trote: mão E e pé D pousam no 1, mão D e pé E no 9; um instante no ar entre os pares |
| `run-loop` | 1–13 | 0,40 | sim | **6,5 m/s** | galope rotatório: pé D 1, pé E 2, voo esticado, mão E 7, mão D 8, voo encolhido; o lombo dobra +18° e estica −14° |
| `attack` | 1–45 | 1,47 | não | 0 (salta 61 cm e volta) | encolhe em 1–3; **armado do 4 ao 11 (0,10 a 0,33 s)**; as mãos saem do chão no 11 e os pés no 14; boca toda aberta no 14; **morde no 15 (0,47 s)**; cai nas mãos no 21 e nos pés no 22; dois sacões de cabeça até ao 27; larga no 28; recua às diagonais até ao 40 |
| `hit` | 1–15 | 0,47 | não | 0 (pé D foge 15 cm e volta) | cabeça atirada para cima e para a esquerda dele, garupa para a direita, mão E no ar; **máximo no 4 e 5 (0,10 a 0,13 s)** |
| `alert` | 1–46 | 1,50 | não | 0 | **cabeça levantada para quem viu até ao 5 (0,13 s)**; focinho ao céu no **13 (0,40 s)**; uiva até ao 36 (1,17 s), a virar da esquerda para a direita; desce |
| `death` | 1–50 | 1,63 | não, segure o fim | 0 | as mãos cedem 1–9; o peito toca e desliza 9–17; cai para a esquerda 17–28; a cabeça pousa por último no 34; parado do 38 em diante |

## Diferenças para o design
- **`attack` acerta no 15 (0,47 s), não no 13.** Com 0,40 s não cabiam um aviso de 0,3 s e um salto com peso. O jogo tem de mudar o quadro do dano.
- `attack` tem 45 quadros (eram 37), `hit` 15 (eram 10) e `death` 50 (eram 44): o recuo, a volta e a queda precisavam de tempo.
- Tudo foi conferido para a câmera a **42°**; o design ainda fala em 52°.

## Regras de jogo
- **Dano do `attack`:** quadros **14 a 16**. O focinho vai de 0,92 a 1,10 m à frente da raiz, a 0,91–0,93 m do chão. Cancelável do 28.
- **Aviso do `attack`:** no 4 ele já está encolhido e o nariz anda só 21 mm até ao 11. Para segurar mais, pare no **8 (0,23 s)**. As mãos saem do chão no 11 (0,33 s).
- **Contorno a 42°, na leve, contra o quadro 1** (parte da área que muda):

| | Frente | Lado | Costas | Diagonal |
|---|---|---|---|---|
| `hit` (4–5) | 117% | 66% e 86% | 130% | 70% |
| `attack`, pose armada | 22% | 70% | 32% | 63% |
| `alert`, uivo | 26% | 50% e 52% | 20% | 47% |

- **`hit`:** o focinho anda 409 mm.
- **`alert`:** o focinho sobe 60 cm. A matilha pode responder a partir do 13; de lá em diante, pode ser cortada para `run-loop`.
- **`death`:** ocupa 0,83 × 1,37 m, até 0,23 m de altura, sem sangue.
- **`run-loop`** aguenta de 0,7 a 1,1 da velocidade (4,5 a 7,1 m/s), mudando a ação na mesma razão.
- **Matilha:** sorteie o quadro inicial do `idle-loop` e a velocidade de cada lobo entre 0,95 e 1,05.

## Sons
| Ação | Quadro |
|---|---|
| `idle-loop` | farejar no 58 |
| `walk-loop` | patas no 1 e no 9 |
| `run-loop` | patas no 1, 2, 7 e 8; respiração no 11 |
| `attack` | rosnar do 3 ao 11; impulso no 12; dentes no 15; patas no 21 e no 22; rosnar dos sacões do 20 ao 27 |
| `hit` | ganido no 2; pata no 9 |
| `alert` | uivo do 11 ao 36 |
| `death` | ganido no 2; peito no 10; corpo no 26; cabeça no 34 |

## Medidas
Pior quadro, na leve, em mm.

| Ação | Pata patina no apoio (até 2) | Pata paira ao apoiar | Abaixo do chão | Emenda |
|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,1 | 0 | 0 |
| `walk-loop` | 0,9 | 0,2 | 0 | 0 |
| `run-loop` | 1,6 | 2,6 (mão E, no 7) | 0 | 0 |
| `attack` | 1,3 | 0,7 | 0 | 0 |
| `hit` | 0,2 | 0,3 | 0,1 | 0 |
| `alert` | 0,0 | 0,1 | 0 | 0 |
| `death` | as mãos escorregam de propósito | 2,4 | 15 (pé E, no 22); 12 no fim | começa no parado |

- **Pernas entre si, cauda e focinho:** nenhum par se cruza à vista. O Revisor viu, no `run-loop` 11 e 12, as mãos a cruzarem-se debaixo do corpo e uma a tocar o pé esquerdo. Medido com cada osso tratado como um cilindro da grossura da perna. É uma régua aproximada, não a malha exacta.
- **Passo maior num quadro:** 310 mm (mão, no 13 do `attack`), 223 mm (mão, no 7 do `run-loop`), 203 mm (nariz, no 2 do `hit`).
- **`idle-loop`:** a cabeça percorre 270 mm de um lado ao outro, uns 24 píxeis vista de frente, devagar (até 30 mm por quadro). O pedido era de 5 a 8: se for muito em matilha, baixe os valores em Z do `pescoco_1` e da `cabeca`.

## Fraco ou simplificado
- **`alert` de costas** muda só 20% do contorno: lê-se pela cauda que sobe e pelas orelhas, mais do que pelo focinho. O som é que chama.
- **`attack` de frente a 42°:** a pose armada muda pouco (22%), porque ele encolhe na direção da câmera. Vê-se o corpo a descer e a cauda a esticar.
- **`attack`:** a cauda salta até 22 cm (30 na ponta) entre o 2 e o 3, ao esticar-se.
- **`death`:** a mão E entra até 14 mm no chão enquanto rola, e o corpo repousa 12 mm abaixo dele, para o pelo não pairar. A mão e o pé de cima (os direitos) acabam a 6 e 7 cm do chão, pela largura do corpo: descem, mas não tocam.
- **Olhos e dedos:** não há ossos. Os olhos não fecham na morte e os dedos mexem num bloco só.
- As patas não se adaptam a rampas: em terreno inclinado, use IK da engine.

## O que balança
Não há ossos extras. O atraso está gravado nas ações, e a engine não precisa de física.

| Ossos | Pai | Movimento gravado |
|---|---|---|
| `cauda_1` → `cauda_2` → `cauda_3` | `pelvis` | mola em cadeia, cada osso mais atrasado do que o anterior |
| `orelha_E`, `orelha_D` | `cabeca` | atraso no trote; no resto, gesto próprio |

Mola por cima é opcional, só nos três `-loop`. Valores de partida, não testados numa engine:

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `cauda_1` a `cauda_3` | 2,0 / 0,6 / 0,2 / 0,05 | 0,3 / 0,1 / 0,7 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com `cauda_1` como raiz, *Gravity* 0,2 e *Damping* 0,5.

## Tocar
Os `.glb` foram abertos em three.js e no Blender, e os `.fbx` no Blender: as sete ações chegam com os ossos no lugar certo. Não testei em Godot nem em Unity.
- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic* e raiz `pelvis`; não é *Humanoid*. Marque *Loop Time* nos três `-loop`.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Nas quatro que não são ciclo, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam no quadro 1 do `idle-loop`: ao acabar, emende sem mistura. Para cancelar no meio ou entrar a andar, misture 0,10 a 0,20 s.
- **`pelvis` e as escápulas têm posição gravada**, não só giro. Não filtre esses canais na importação.
- **Mixamo**: não aceita quadrúpedes. Estas ações não passam por lá.

## Regerar
Da raiz do repositório:

```
python3 personagens/lobo/animacao.py provar SAIDA.glb [ação ...]
python3 personagens/lobo/animacao.py medir [ação ...]
python3 personagens/lobo/animacao.py exportar
python3 personagens/lobo/animacao.py conferir ANTES
python3 estudio/inspecionar_glb.py personagens/lobo [leve]
```
- `modelo.py` exporta **sem** ações: depois dele, corra sempre `exportar`.
- `ANTES` é uma pasta com cópia dos quatro ficheiros do modelo.
- As prévias saem de `personagens/animais/previa.js` (opções no topo do ficheiro). As que acabam em `_alto`, e a `folha_alto.png`, são a leve a 42°.
- **Outros animais:** `personagens/animais/animacao.py` tem o ciclo de patas (`passos`), a sola que rola (`Sola`), o atraso da cauda e das orelhas (`arrastar`), o pouso no chão (`assentar`), as medidas e a escrita no `.glb`. Só foi usado com o lobo: com a ovelha e o javali, que têm cascos, falta provar.
