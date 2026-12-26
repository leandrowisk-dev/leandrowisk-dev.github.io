# Brás Carvalhal: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (58 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.
Malha, pesos, UV e imagens são os aprovados: posições, normais, UV, ossos, pesos, índices, materiais e imagens dos dois `.glb`, e malha, UV, pesos, ossos e imagens dos dois `.fbx`, conferem valor a valor com os de antes das ações.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–84 | 2,77 | sim | 0 | meio passo atrás, o pau como carga; espreita quem manda do 10 ao 33 e do 57 ao 80; do 34 ao 54 a mão E larga o pau, puxa a correia do cesto (42) e volta |
| `walk-loop` | 1–29 | 0,93 | sim | **1,11 m/s** | pé D apoia no 1, pé E no 15; pau a duas mãos; o cesto range |
| `run-loop` | 1–21 | 0,67 | sim | **2,16 m/s** | pé D apoia no 1, pé E no 11; pau só na D; a E, de punho fechado, vai e vem 2 a 4 cm à frente do peito; o cesto bate-lhe nas costas |
| `attack` | 1–47 | 1,53 | não | 0 (pé D entra 47 cm e volta) | recua o pé E e leva o pau por cima do ombro esquerdo; arma no **8 (0,23 s)**; **segura do 8 ao 17 (0,23 a 0,53 s) a carregar**; o pé D entra e o pau bate de cima, em diagonal; **acerta no 22 (0,70 s)**; ressalta, recua em dois passos (28 a 41) |
| `hit` | 1–16 | 0,50 | não | 0 (pé D recua 15 cm e volta) | o cesto puxa-o para trás, **máximo no 4 a 5 (0,10 a 0,13 s)**; não larga o pau |
| `alert` | 1–34 | 1,10 | não | 0 | **a cabeça sobe para ti até o 4 (0,10 s)** e o cesto salta; ergue o pau atravessado por cima da cabeça, **pose no 13 (0,40 s)**; sacode-o duas vezes a chamar gente até o 22 (0,70 s); volta |
| `death` | 1–66 | 2,17 | não, segure o fim | 0 | as mãos abrem (4 E, 5 D); dois passos para trás; o pau cai à frente, **no chão no 16**; **sentado contra o cesto no 24 (0,77 s)**, a olhar as mãos: **último suspiro** nos ombros (sobe até o 32, larga até o 38) e a cabeça vai caindo do 30 ao 41; o cesto tomba para a direita dele do 41 em diante; **deitado de lado no 51 (1,67 s)**; parado do 60 em diante |

- **Aviso do `attack`:** a pose armada dura 0,30 s, com o cesto a aparecer do lado direito e o pau alto do esquerdo; a cara fica à vista de frente, porque o antebraço esquerdo não passa à frente dela. Não congela: a bacia desce 3 cm e recua 3, o tronco torce mais e a ponta do pau recua 28 cm. O avental fica pousado na coxa direita: a barra da frente sobe 1 cm do 8 ao 17. Contra o quadro 1, a 42°, na leve, o contorno muda 58 a 66% de frente, 58 a 77% dos lados e 64 a 76% de costas. Para segurar mais, pare no **13 (0,40 s)**.
- **Dano do `attack`:** quadros **21 a 23 (0,67 a 0,73 s)**. A ponta do pau chega a **1,37 m à frente no 22**, a 1,50 m de altura, e a 1,42 m no 23, a 1,37 m; no 21 ainda vai a 1,13 m, a 1,86 m de altura. A bacia avança 40 cm do 17 ao 22. Cancelável até o 17 (ainda não bateu) e do 30 em diante.
- **`hit`:** a 42°, na leve, muda 33% de frente, 68 e 57% de lado, 34% de costas, 42% na diagonal, com o máximo do 4 ao 6. A cabeça anda 26 cm.
- **`alert`:** 48% de frente, 60% de lado, 65% de costas. O pau fica atravessado por cima da cabeça; no golpe, sobe de lado e desce. Do 22 em diante pode emendar em `run-loop`, com mistura de 0,15 s.
- **`idle-loop`:** discreto: a cabeça anda 32 mm. É o tipo que espera ordens.
- **`death`:** o corpo com o cesto ocupa cerca de 1,45 × 1,06 m, e o ponto mais alto fica a 45 cm. O pau para a uns 60 cm dos pés, à frente. Sem sangue.

## Sons
| Ação | Quadro |
|---|---|
| `idle-loop` | correia e cesto a ranger no 42 |
| `walk-loop` | passos no 1 e no 15; cesto no 8 e no 22 |
| `run-loop` | passos no 1 e no 11; cesto nas costas no 3 e no 13 |
| `attack` | sola no 6 e no 9; pau a cortar o ar no 20; golpe no 22; passos no 35 e no 41 |
| `hit` | golpe no 2; raios a bater no cesto no 4; pé no 5 |
| `alert` | cesto no 4; pé no 9 |
| `death` | golpe no 2; passos no 7 e no 12; pau no 16; cesto e corpo no 24; ombro no 48; cabeça no 51 |

## Medidas

Pior quadro, em mm, cheia / leve.

| Ação | Pé patina (até 2) | Mão ao pau | Pau, cesto e raios dentro do corpo ou da roupa | Emenda |
|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,1 / 0,7 | não | 0,0 |
| `walk-loop` | 0,1 / 0,3 | 0,1 / 0,8 | não | 0,0 |
| `run-loop` | 0,0 / 0,6 | 0,1 / 0,2 | não | 0,0 |
| `attack` | 1,1 / 1,8 | 0,4 / 1,9 | cesto na túnica 2 / 0 (17) | 0,0 nas duas pontas |
| `hit` | 1,5 | 0,3 / 1,4 | cesto na túnica 6 / 0 (6) | 0,0 nas duas pontas |
| `alert` | 0,0 / 0,1 | 0,4 / 0,9 | cesto na túnica 3 / 0 (17) | 0,0 nas duas pontas |
| `death` | — | 0,1 / 1,3 até largar | cesto na túnica 22 / 6, sentado em cima dela (29) | 0,0 no começo |

Os raios não tocam na cabeça nem no cabelo em quadro nenhum, e o pau não entra no corpo nem na roupa. A mão E, fechada na correia, aperta a túnica até 9 / 5 no `idle-loop`; no `run-loop` passa 22 a 42 à frente do peito. Fora da `death`, nada desce abaixo do chão.

Passo por quadro (mm, entre parênteses o quadro):

| Ação | Bacia | Joelhos | Pés | Mão D | Cabeça | Cesto |
|---|---|---|---|---|---|---|
| `walk-loop` | 6 | 67 | 92 | 16 | 9 | 13 |
| `run-loop` | 12 | 74 | 103 | 34 | 24 | 30 |
| `attack` | 102 (19) | 101 (32) | 114 (31) | 173 (20) | 209 (19) | 274 (20) |
| `hit` | 38 (2) | 53 (10) | 62 (3) | 80 (2) | 132 (2) | 156 (2) |
| `alert` | 15 | 62 | 47 | 168 (26) | 77 (2) | 76 (2) |
| `death` | 81 (18) | 81 (23) | 88 (9) | 169 (47) | 119 (2) | 132 (2) |

Pouso no fim da `death` (mm entre o chão e o ponto mais baixo, na leve): cabeça 23, cabelo 10, mão E 2, mão D 0, tronco 24, perna D 8, pé D 1, cesto 2, raios 25, pau 0, bainha 5, avental −4. A perna esquerda pousa em cima da direita: por isso fica a 139. Ao tombar, a mão D roça o chão 13 no 46, e um canto do avental entra até 29 / 32 no 49.

Braços (`comum/bracos.py`): ombro, cotovelo e punho dentro do alcance humano em todos os quadros das sete ações, e nenhuma junta muda de giro mais de 30° entre quadros vizinhos.
As mãos ficam sempre a 250 mm (direita) e 640 mm (esquerda) da ponta lisa. Só largam no `idle-loop` (E, 34 a 54), no `run-loop` (E, punho livre) e na `death`.

## Fraco ou simplificado
- **`idle-loop`:** o puxão da correia mal se vê de costas e de frente: a mão passa por trás do pau.
- **`attack`, costas:** o cesto tapa o corpo; lê-se o pau que cruza por cima dele.
- **`attack`, a 45° do lado esquerdo dele:** o pau passa à frente da cara num só quadro (19), a caminho do golpe.
- **`alert`, a 45° do lado esquerdo dele:** o antebraço tapa meia cara enquanto segura o pau no alto. De frente e do outro lado vê-se.
- **Avental e túnica:** têm pesos um pouco diferentes, e quando uma folha da saia abria mais a túnica furava-o. As folhas acertam-se entre si, quadro a quadro (`avental_por_cima`). Sobram pontos de poucos milímetros na bainha, na leve, no 22 e no 23 do `attack`; no jogo são menos de um pixel.
- **Avental na pose armada do `attack`:** com a bacia torcida e o pé preso, o cálculo que tapa a perna levantava a folha direita sozinha. Do 3 ao 22, as folhas da frente viram-se para onde aponta a coxa (`folha_na_coxa`), 4 a 6° mais caídas. Medido do 8 ao 17, cheia / leve: barra da frente 600 a 620 / 598 a 618 mm do chão, folha direita sempre abaixo da coxa, folga da barra à coxa até 129 / 111 mm, perna fora do pano 0 / 0, túnica por cima do avental 0,1 / 2,9.
- **`death`, saia:** vai com as coxas até ele se sentar; ao tombar, a folha de trás cai para o chão com o peso até encostar na perna (`pano_deitado`). É um pouso calculado, não uma simulação. A borda do avental fica 2 a 3 cm levantada junto à barriga.
- **`death`, pau:** o voo é um arco até o ponto de repouso, não uma simulação de choque.
- **Saia:** com uma folha por lado não dobra no joelho; de lado, a frente fica lisa por cima da coxa na corrida e no golpe.
- **Dentro do cesto** é escuro, e o fundo dele vê-se quando está deitado: é o modelo aprovado.
- Não há osso de olho: o olhar é a cabeça.
- **Diferenças para o design:** a pose `arma` do Modelador tapava a cara com o antebraço; aqui arma por cima do ombro esquerdo. No `run-loop`, a esquerda deixou de segurar a correia: encostada ao peito, a mão parecia colada à barriga. Os números das ações no `design.json` e no `design.md` são os entregues.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | o pau: preso à mão; só se solta na `death`, no 4 a 5 |
| `sec_cesto` | `mixamorig:Spine2` | cesto, raios e ponta de baixo das correias: mola curta, chega atrasado ao peito; na `death` apoia no chão |
| `sec_saia_FE`, `sec_saia_FD`, `sec_saia_F`, `sec_saia_T` | `mixamorig:Hips` | túnica e avental: frente esquerda, frente direita, meio e costas |

Os pesos são os do Modelador (até 4 ossos por vértice).

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 1,6 / 0,6 / 0,6 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_cesto` | 3,0 / 0,5 / 0,2 / 0,05 | 0,3 / 0,15 / 0,85 / 0,6 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_saia_*` como raízes e as coxas como *Capsule Collider*; *BoneSpring* no cesto; *Gravity* 0,8 e *Damping* 0,5. O cesto precisa de um limite de ângulo de uns 5°, para não entrar nas costas.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. As ações da leve foram vistas em three.js; não testei os arquivos dentro do Godot nem do Unity.
Todo `sec_*` tem canais gravados nas sete ações. Não os filtre na importação: sem eles a saia sai do lugar e o pau fica na mão do morto.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`, e a `death` começa nela. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.
- **Em grupo**: comece cada um num ponto diferente do `idle-loop`, para não puxarem a correia ao mesmo tempo.

## O que se perde no Mixamo
O `bras-carvalhal_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação, como o dos outros personagens. Lá, saia, cesto e pau vão presos ao osso-pai: sem balanço e sem o pau cair. As sete ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/bras-carvalhal/animacao.py   DESTINO=personagens/bras-carvalhal
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM bracos $TRAB
python3 $ANIM saltos $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM contorno $TRAB hit attack alert
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/bras-carvalhal
```
- Só uma ação mudou: o nome dela no fim de `resolver`, `saltos` e `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- A variável `SEM_PANO` no ambiente, com qualquer valor, salta os panos: serve para ver o corpo depressa. Tire-a (`unset`) antes de resolver a valer.
- Refazer o modelo apaga as ações: corra depois `materiais.py aplicar` e `exportar`.

As prévias sem sufixo são vistas de lado; as com `_alto`, a 42°, a câmera do jogo. `animacoes/quadros_42.png` tem os quadros-chave das sete ações na leve, a 42°, de frente, a 45°, de lado e de costas; `rig_teste.png` tem as poses-chave.
