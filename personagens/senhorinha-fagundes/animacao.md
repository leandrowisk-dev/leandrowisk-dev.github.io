# Senhorinha Fagundes: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (60 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.
Malha, pesos, UV e imagens são os aprovados: posições, normais, UV, pesos, índices e imagens dos dois `.glb` conferem valor a valor com os de antes das ações.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–110 | 3,63 | sim | 0 | as duas mãos na vara, em pé à frente; só o peito enche. Do 40 ao 88 a cabeça vai da esquerda para a direita e para três vezes: conta as portas |
| `walk-loop` | 1–34 | 1,10 | sim | **0,87 m/s** | pé D apoia no 1, pé E no 17 a 18; a pazinha pousa com o pé esquerdo, recua com o chão e ergue-se 7 cm |
| `run-loop` | 1–22 | 0,70 | sim | **2,00 m/s** | pé D apoia no 1, pé E no 11 a 12; tronco à frente, a esquerda segura o lenço no cinto, a vara vai inclinada e não toca no chão |
| `attack` | 1–46 | 1,50 | não | 0 (pé E avança 44 cm e volta) | puxa a vara para trás 1–8, com a ponteira perto da mão da frente; **pose armada 8 a 17 (0,23 a 0,53 s)**; a bacia arranca no 17, o tamanco E bate no 20 e a vara corre pela mão da frente; **acerta no 21 (0,67 s)**; trava até o 25; recolhe; a pazinha bate no chão no 38 a 39 (1,25 s) |
| `hit` | 1–18 | 0,57 | não | 0 (pé D recua 15 cm e volta) | peito e cabeça atirados para trás e para a direita, **máximo no 5 (0,13 s)**; a vara abre para o lado, com o pé dela no chão; a mão E vai à bolsa; olha para quem bateu |
| `alert` | 1–38 | 1,23 | não | 0 | **a cabeça vira para o inimigo até o 4 (0,10 s)**, com o corpo a recuar; a mão D nunca larga a vara, que roda na palma dela do 4 ao 12 e sobe com o braço; **vara por cima do ombro, a ponteira a descer para a cara dele, no 13 (0,40 s)**; segura até o 26 (0,83 s); desce rodando na mesma mão até o 32, quando a esquerda volta à vara; a pazinha volta ao chão no 34 (1,10 s) |
| `call_group` | 1–46 | 1,50 | não | 0 | mão E à boca; **assobia do 9 (0,27 s) ao 16 (0,50 s)**; ergue o pé da vara e **aponta com ele no 24 (0,77 s): o chamado vale aqui**; segura até o 33; a pazinha bate no 41 (1,33 s) |
| `death` | 1–80 | 2,63 | não, segure o fim | 0 | mão E à bolsa, e não a larga mais; joelho D no chão no 18, joelho E no 24, com os pés deitados para trás e os tamancos por fora da barra da saia; no 32 endireita-se, tenta levantar-se e não consegue; a vara tomba a partir do 39; **a mão D larga-a de vez no 43** e a vara cai sozinha, para a frente e para a direita; o peito e a vara batem no 50 a 52, a mão D bate de palma no 53 a 54, a cara por último no 57; pano parado do 70 em diante |

- **Aviso do `attack`:** a pose armada dura 0,30 s, com a ponta a mexer menos de 2 cm por quadro. Para segurar mais, pare no **14 (0,43 s)**.
- **Corpo do `attack`:** estocada de lança. Armado, a bacia recua 13 cm e baixa 9, o peito vira uns 55° para o lado da vara e a mão da frente fica a 43 cm da ponteira. Do 17 ao 22 a bacia avança 48 cm e desce mais 5, o pé esquerdo investe 44 cm, e a vara corre 42 cm pela mão da frente. O pé direito não sai do lugar; levanta só o calcanhar.
- **Dano do `attack`:** quadros **20 a 22**. A ponteira sai de 0,78 m à frente (armada) e chega a **1,71 m no 21**, à altura de 1,33 m: corre 0,93 m em quatro quadros, 1,43 m no 20 e 1,73 m no 22. Cancelável do 28 em diante.
- **`alert`:** do 13 em diante o jogo pode emendar em `run-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **`call_group`:** pode ser interrompida entre o 9 e o 24: o chamado só vale no 24.
- **`hit`:** muda o contorno, a 42° e contra o quadro 1, na leve: 39% de frente, 45% de lado, 40% de costas, 38% na diagonal, com o máximo no 5. A cabeça anda 32 cm.
- **`death`:** o corpo ocupa cerca de 1,75 × 0,85 m, com a vara solta ao lado, à direita dela. Sem sangue.

## Sons
| Ação | Quadro |
|---|---|
| `walk-loop` | passos no 1 e no 17; pazinha no 17 |
| `run-loop` | passos no 1 e no 11 |
| `attack` | vara a correr na mão no 18; tamanco no 20; golpe no 21; pazinha no 38 |
| `hit` | golpe no 2 |
| `alert` | vara a cortar o ar no 8; pazinha no 34 |
| `call_group` | assobio no 9; pazinha no 41 |
| `death` | pazinha a fincar no 9; joelhos no 18 e no 24; vara no 50; corpo no 51; mão no 54; cabeça no 57 |

## Medidas

Pior quadro, mm, cheia / leve.

| Ação | Pé patina (até 2) | Mão à vara (até 3) | Vara dentro do corpo ou da roupa | Emenda com o parado |
|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,1 / 0,8 | não | 0,0 |
| `walk-loop` | **4,6** num quadro só, ao tirar o pé | 0,1 / 1,3 | não | 0,0 |
| `run-loop` | 0,0 | 0,1 / 0,4 | não | 0,0 |
| `attack` | 0,1 | 0,4 / 2,3 | roça o lenço, até 18 / 43 na armada e ao recolher; saia, 30 / 29 no 38, ao pousar | 0,1 |
| `hit` | 0,0 no apoio | 0,2 / 0,7 | saia, até 21 / 13 do 3 ao 14; a pazinha afunda 14 / 11 no chão ao inclinar | 0,1 |
| `alert` | 0,0 | 0,3 / 1,1, em todos os quadros | roça a manga D ao rodar, até 29 no 28 / 12 no 8 | 0,1 |
| `call_group` | 0,0 | 0,2 / 0,8 | manga D, 32 na cheia no 34 e 35; saia, 11 / 8 no 41 | 0,1 |
| `death` | 0,0 no apoio | 0,3 / 1,4 até largar | ao cair, do 43 ao 45: raspa a manga e o rolo da manga, até 72 na cheia | 0,2 no começo |

A régua também acusa a vara dentro do peito e da cabeça na `call_group` e ao recolher no `attack` (cheia), dentro do rolo da manga E na pose armada (leve) e dentro do lenço na `death` (43 a 45): é falso. Visto de perto, de dois ou três lados, ela passa por fora. O mesmo na manga D do `alert`, no 28: de quatro lados a vara vê-se inteira por fora.

Passo por quadro (juntas, mm, entre parênteses o quadro):

| Ação | Bacia | Joelhos | Pés | Cabeça |
|---|---|---|---|---|
| `walk-loop` | 5 | 61 | 81 | 6 |
| `run-loop` | 8 | 78 | 105 | 16 |
| `attack` | 139 (19, no golpe) | 121 (17, no golpe) | 148 (18, no golpe) | 223 (19, no golpe) |
| `hit` | 50 | 63 (2) | 75 (3) | 144 (2) |
| `alert` | 21 | 16 | 0 | 79 (2) |
| `call_group` | 25 | 24 | 0 | 51 (6) |
| `death` | 104 (14) | 148 (15) | 103 (20) | 196 (44) |

A ponta da vara corre até 59 cm por quadro no `attack` (6), ao deitar-se, e 79 cm no `alert` (28, o pé da vara; 73 no 8), ao rodar na mão. No golpe corre 31 cm por quadro.

Pouso no fim da `death` (`python3 personagens/camponeses/comum/pouso.py senhorinha-fagundes [leve]`, mm entre o chão e o ponto mais baixo, cheia / leve): cabeça -2 / 0, cotovelos -2 e 0 / 3 e 4, pés 10 e 4 / 7 e 1, joelhos 46 e 37 / 46 e 37, bacia -15 / 5, ombros 34 e 82 / 39 e 97, mão E -19 / -18, debaixo do peito, mão D 4 / 4, de palma no chão.
Está de bruços: o peito pousa na mão esquerda e na bolsa, e os ombros e os joelhos ficam um pouco acima, com o pano por baixo. A vara fica assente em dois pontos, o pé e o meio; o resto, até 18 mm acima, é a curva dela. A beira do lenço entra até 37 mm no chão, no fim, e a saia até 45 num quadro (16) e 40 enquanto ela está de joelhos; a mão direita entra 22 mm num quadro só (54), ao bater. Não se vê.

Saia de trás a 42°, vista de 90°, 140°, 180° e 220°, nas duas versões, quadro a quadro:
- `death`, 12 a 52: sola rodeada de saia, até 1 cm² (21 na leve, 25 na cheia; eram 82); avesso até 8 cm² do 14 ao 47 e até 15 do 48 ao 52, já a pousar (eram 156).
- `run-loop`: avesso até 9 cm² (eram 38).

Braços (`comum/bracos.py`): `idle-loop`, `walk-loop` e `run-loop` ficam dentro do alcance humano. Fora do limite:
- `attack`: punho esquerdo de lado a 51° (limite 45°) na pose armada, do 10 ao 16; o braço esquerdo gira depressa no 6 e no 7.
- `hit`: o braço esquerdo larga a vara depressa no 2 e no 3, a 34° (limite 30°).
- `alert`: cotovelo e punho rápidos ao pegar e largar o movimento: esquerdo no 4 e no 33, a 36°, direito no 4 e no 35, a 40° (limite 30°).
- `call_group`: um quadro rápido em cada braço (18 e 39), a 34° e 31° (limite 30°).
- `death`: punho direito de lado até 60° (limite 45°) do 41 ao 44, na queda, ao largar a vara; gira depressa no 44 e no 54.

## Fraco ou simplificado
- `death`, do 13 ao 51: a saia segue poses procuradas (`SAIA_DE_JOELHOS`), não a simulação, que com dois ossos atrás prendia o pano nos tamancos. Do 53 em diante, deitada, vê-se avesso por baixo da barra, como antes.
- `attack` visto de frente a 42°: a vara aponta para a câmera e encurta; lê-se pelo corpo que desce e avança. De lado, de costas e na diagonal lê-se a vara a sair.
- `attack`: a ponta do lenço salta para trás no golpe, até 31 cm num quadro (19). É o pano mais rápido dela.
- `alert`: enquanto a vara roda (6 a 11 e 27 a 31), os dedos da direita abrem uns 26° e ela gira apoiada na palma; a mão esquerda está na bolsa.
- O lenço enche como um balão nos ombros com os braços em baixo: é dos pesos aprovados, não da animação. Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a vara: corre na mão, gira nela e, na `death`, cai sozinha |
| `sec_lenco_T` | `mixamorig:Spine2` | a ponta de trás do lenço: pende a prumo, atrasa com o corpo e pousa na saia |
| `sec_saia_FE`, `sec_saia_FD`, `sec_saia_F`, `sec_saia_T` | `mixamorig:Hips` | saia: frente esquerda, frente direita, meio e costas |
| `sec_saia_FF`, `sec_saia_TT` | `sec_saia_F`, `sec_saia_T` | a barra da frente e a de trás |

Os pesos são os do Modelador (até 4 ossos por vértice).

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 1,6 / 0,6 / 0,6 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_lenco_T` | 1,0 / 0,5 / 0,8 / 0,04 | 0,25 / 0,08 / 0,3 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_saia_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js.
Todo `sec_*` tem giro, posição e escala gravados nas oito ações. Não filtre esses canais na importação: sem eles a saia e a vara saem do lugar.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a vara não corre na mão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert`, `call_group` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit`, `alert` e `call_group` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `senhorinha-fagundes_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia, lenço e vara vão presos ao osso-pai: sem balanço e sem a vara correr na mão. As oito ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/senhorinha-fagundes/animacao.py   DESTINO=personagens/senhorinha-fagundes
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM saltos $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/senhorinha-fagundes
```
- Só uma ação mudou: o nome dela no fim de `resolver`, `saltos` e `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- `SEM_PANO=1` antes de `resolver` salta a saia e o lenço: serve para ver o corpo em um ou dois minutos.
- Com a mão fora da vara, o braço vai de junta em junta entre as poses provadas do `pose.py` (`por_juntas`): se uma delas mudar, refaça `base`.

As prévias com `_alto` são vistas a 42°, a câmera do jogo; as poses-chave das duas versões estão em `rig_teste.png`.
