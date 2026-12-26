# Marinha Carreira: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (63 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.
Malha, pesos, UV e imagens são os aprovados: posições, normais, UV, ossos, pesos, índices, materiais e imagens dos dois `.glb`, e malha, UV, pesos e imagens dos dois `.fbx`, conferem valor a valor com os de antes das ações.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–70 | 2,30 | sim | 0 | não sabe estar parada: o peso vai para a esquerda dela no 14 e para a direita no 46, com o calcanhar do pé solto a levantar; a meio olha para a saída |
| `walk-loop` | 1–27 | 0,87 | sim | **1,29 m/s** | pé D apoia no 1, pé E no 14; a mão E não larga a correia, a D balança a faca baixa |
| `run-loop` | 1–17 | 0,53 | sim | **3,60 m/s** | pé D apoia do 1 ao 6, pé E do 9 ao 14; entre um e outro os dois pés estão no ar (7–8 e 15–16); a mão E bombeia, a D leva a faca baixa, com a ponta para a frente |
| `attack` | 1–38 | 1,23 | não | 0 (pé D investe 36 cm e volta) | cai sobre o pé de trás e arma no **5 (0,13 s)**; **segura do 5 ao 14 (0,13 a 0,43 s) a carregar cada vez mais**; o pé D investe e a lâmina sobe de baixo, da direita dela para a esquerda; **acerta no 17 (0,53 s)**; salta para trás no 23 a 26 e fica em guarda; parada do 36 em diante |
| `hit` | 1–11 | 0,33 | não | 0 (recua 10 cm e volta) | peito e cabeça para trás e para a direita, **máximo no 4 (0,10 s)**; salta com os dois pés no 2 a 3; a mão E larga a correia |
| `alert` | 1–30 | 0,97 | não | 0 | **a cabeça e os ombros saltam para ti até o 4 (0,10 s)**; pé D para trás e corpo a baixar; **posição de partida no 12 (0,37 s)**: peito quase deitado, cara levantada, faca pronta; segura até o 21 (0,67 s) a encolher a mola; volta |
| `death` | 1–56 | 1,83 | não, segure o fim | 0 | o golpe vira-a (4); dois passos para trás a perder os pés; **a faca sai da mão no 12**, bate no chão no 22 e resvala até o 29; joelhos no chão no 20 a 21, mão E no 22 a 23; aguenta-se um terço de segundo; **tomba, com a cara no chão no 37 (1,20 s)**; pontas e trança pousam até o 42; parada do 46 em diante |

- **Aviso do `attack`:** a pose armada dura 0,30 s, com o braço da faca aberto para trás e o esquerdo esticado para o alvo. Não congela: a faca ainda recua 22 cm, o tronco torce mais e a bacia desce 2 cm. Para segurar mais, pare no **13 (0,40 s)**.
- **Dano do `attack`:** quadros **16 a 18**. A ponta da faca vai de 0,56 m atrás (armada, 13) a **1,12 m à frente no 17**, a 1,02 m de altura, e sobe a 1,5 m do lado esquerdo dela. A bacia avança 27 cm do 14 ao 17. Cancelável do 28 em diante.
- **`alert`:** do 12 em diante o jogo pode emendar em `run-loop`, com mistura de 0,10 a 0,15 s: é a pose de que ela arranca.
- **`hit`:** muda o contorno, a 42° e contra o quadro 1, na leve: 57% de frente, 70 e 79% de lado, 62% de costas, 60% na diagonal, com o máximo no 4. A cabeça anda 40 cm.
- **`idle-loop`:** a cabeça anda 72 mm de lado a lado, uns 6,5 px no jogo; o contorno muda 15 a 20%.
- **`death`:** o corpo ocupa cerca de 1,67 × 0,80 m, com a trança estendida e a faca solta a 65 cm, à direita dela. O ponto mais alto fica a 39 cm. Sem sangue.

## Sons
| Ação | Quadro |
|---|---|
| `walk-loop` | passos no 1 e no 14 |
| `run-loop` | passos no 1 e no 9 |
| `attack` | sola no 5; lâmina a cortar o ar no 15; golpe no 17; salto a pousar no 27 |
| `hit` | golpe no 2; pés no 4 |
| `alert` | pés no 9 a 11 |
| `death` | golpe no 2; joelhos no 20; faca no 22; corpo no 36; cabeça no 37 |

## Medidas

Pior quadro, em mm, cheia / leve.

| Ação | Pé patina (até 2) | Mão à faca | Faca dentro do corpo ou da roupa | Emenda |
|---|---|---|---|---|
| `idle-loop` | 0,2 | 0,0 / 0,1 | não | 0,0 |
| `walk-loop` | 0,7 | 0,0 / 0,1 | não | 0,0 |
| `run-loop` | 0,1 | 0,0 / 0,1 | não | 0,0 |
| `attack` | 0,3 | 0,0 / 0,1 | não | 0,0 nas duas pontas |
| `hit` | 0,0 | 0,0 / 0,1 | não | 0,0 nas duas pontas |
| `alert` | 0,0 | 0,0 / 0,1 | não | 0,0 nas duas pontas |
| `death` | — | 0,0 / 0,1 até largar | não; afunda 11 / 3 no chão num quadro (22), ao bater | 0,0 no começo |

Passo por quadro (mm, entre parênteses o quadro):

| Ação | Bacia | Joelhos | Pés | Mão D | Cabeça |
|---|---|---|---|---|---|
| `walk-loop` | 5 | 79 | 106 | 31 | 8 |
| `run-loop` | 18 | 130 | 152 | 125 | 19 |
| `attack` | 102 (14) | 176 (14) | 190 (15) | 543 (15, no golpe) | 146 (14) |
| `hit` | 52 | 78 | 72 | 250 (2) | 174 (2) |
| `alert` | 46 | 89 | 101 | 72 | 113 (8) |
| `death` | 100 (18) | 106 (18) | 100 (11) | 232 (2) | 197 (2) |

Pouso no fim da `death` (mm entre o chão e o ponto mais baixo): cabelo −14, rosto 3, mão E 6, mão D 2, perna D 4, pé D 8, peito 20. A perna esquerda pousa em cima da direita: por isso o joelho e o pé E ficam a 128 e 66. A bainha da saia entra até 83 no chão ao tombar e fica 77 num canto, a capinha 37: não se vê.

Pontas e trança na `death` (mm, cheia / leve):

| | De gatas (26 a 32) | No fim (45 a 56) |
|---|---|---|
| Ponta esquerda | cai para o lado esquerdo da saia; o nó desce de 579 para 397 / 572 para 391 e assenta no 30 | sobre a saia; vão por baixo do nó 10 / 10 |
| Ponta direita | cai para o lado direito; o nó desce de 458 para 377 / 455 para 375 | no chão; vão por baixo do nó 3 / 2 |
| Trança | passa por cima do ombro direito e pende ao lado da cabeça; a ponta está abaixo do topo do canudo desde o 26 | no chão, atrás da cabeça, com o fio claro à vista de 0°, 45°, 90°, 270° e 315°; nenhum ponto abaixo do chão |

A trança anda até 164 mm num quadro (19 a 25) e não passa à frente da cara. Calça à frente da saia, a 42° e de oito lados, do 33 ao 56: até 5 / 10 cm², só no 33 a 35; zero do 36 em diante.

Braços (`comum/bracos.py`): dentro do alcance humano em todas as ações. O golpe do `attack` chega a 26° de troca de giro por quadro (limite 30).

Frente da bainha (`animacao.py bainha`), pior quadro, cheia / leve. Parada, a borda está a 109 / 110 mm à frente da canela e mede 100%:

| Ação | Comprimento até | À frente do joelho ou da canela | Bico entre vizinhos |
|---|---|---|---|
| `run-loop` | 101 / 102% | 51 / 55 mm | 18 / 15 mm |
| `walk-loop` | 90 / 89% | 66 / 60 mm | 20 / 17 mm |

Na corrida a saia abana duas vezes por ciclo, uma por passo, 1,0 a 1,2 quadros depois da coxa que sobe. A bainha anda até 114 mm por quadro.

## Fraco ou simplificado
- **Costas do `attack` e do `alert`:** a faca lê-se menos; lê-se o corpo que baixa e as pontas da capinha.
- **`run-loop`, pontas da capinha:** o Modelador pedia até 50° na direita. O troço de cima anda entre 45 e 53°, o de baixo dobra mais. Não achei avesso a mais nem pano no corpo.
- **`death`, pontas e trança do 21 em diante:** cada nó vai, com mola e arrasto, para onde o pano pende (`QUEDA`), com o corpo e o chão a empurrar. É uma queda guiada, não uma simulação. Do 21 ao 25 ainda descem do salto: a trança está acima do canudo.
- **`death`, ponta esquerda:** com dois ossos por ponta, a dobra do meio faz um bico, mais visível na cheia, do 28 ao 37.
- **`death`, ponta direita:** o nó pousa no chão, mas o meio desce em rampa da ilharga e fica 6 a 9 cm acima dele. De perto e por trás, na cheia, a beira mostra um risco escuro.
- **`death`, faca:** o voo é um arco calculado até o ponto de repouso, não uma simulação de choque.
- **`run-loop`, saia:** a frente não é simulada. Cada painel cai a prumo e a coxa empurra-o (`saia_assente`); o pano que sobraria à frente do joelho sobe, e a bainha encurta até 74% nesse ponto. Fazê-la dobrar no joelho pedia mais ossos. De lado, a frente fica redonda por cima da coxa.
- **`attack`, trança:** roça o canudo até 11 mm, em 4 quadros.
- **Saia:** a coxa de trás vê-se abaixo da bainha quando ela está ajoelhada ou deitada (`alert`, `death`).
- Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a faca: presa à mão; só se solta na `death`, no 12 |
| `sec_ponta_E1` → `sec_ponta_E2` | `mixamorig:Spine2` | a ponta esquerda da capinha, em dois troços |
| `sec_ponta_D1` → `sec_ponta_D2` | `mixamorig:Spine2` | a ponta direita da capinha |
| `sec_tranca_1` → `sec_tranca_2` | `mixamorig:Head` | a trança |
| `sec_saia_FE`, `sec_saia_FD`, `sec_saia_F`, `sec_saia_T` | `mixamorig:Hips` | saia: frente esquerda, frente direita, meio e costas |

Os pesos são os do Modelador (até 4 ossos por vértice).

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 1,6 / 0,6 / 0,6 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_ponta_*` | 0,8 / 0,4 / 0,5 / 0,03 | 0,2 / 0,06 / 0,25 / 0,2 |
| `sec_tranca_*` | 1,0 / 0,5 / 0,8 / 0,03 | 0,25 / 0,08 / 0,3 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_saia_*` como raízes e as coxas como *Capsule Collider*; *BoneSpring* nas pontas e na trança; *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. As ações da leve foram vistas em three.js; não testei os arquivos dentro do Godot nem do Unity.
Todo `sec_*` tem canais gravados nas sete ações. Não os filtre na importação: sem eles a saia sai do lugar e a faca fica na mão da morta.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`, e a `death` começa nela. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `marinha-carreira_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação, como o dos outros personagens. Lá, saia, pontas, trança e faca vão presas ao osso-pai: sem balanço e sem a faca cair. As sete ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/marinha-carreira/animacao.py   DESTINO=personagens/marinha-carreira
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM bracos $TRAB
python3 $ANIM saltos $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM contorno $TRAB hit
python3 $ANIM bainha $TRAB run-loop walk-loop
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/marinha-carreira
```
- Só uma ação mudou: o nome dela no fim de `resolver`, `saltos` e `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- `SEM_PANO=1` antes de `resolver` salta os panos: serve para ver o corpo depressa.
- Refazer o modelo apaga as ações: corra depois `materiais.py aplicar` e `exportar`.

As prévias com `_alto` são vistas a 42°, a câmera do jogo. `animacoes/quadros_42.png` tem os quadros-chave das sete ações na leve, a 42°, de quatro lados; `rig_teste.png` tem as poses-chave.
