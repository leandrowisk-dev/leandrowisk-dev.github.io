# Garcia Barreiro: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (58 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.
Malha, normais, UV, ossos, pesos, índices, material e imagens dos dois `.glb` conferem valor a valor com os aprovados, menos a UV do fundo do fundilho, que o `exportar` acerta (`acerto_uv.py`): 8 triângulos na leve, 13 na cheia. O `_mixamo.fbx` é o mesmo.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–90 | 2,97 | sim | 0 | plantado, os pés e o chuço não saem do sítio; no 38 abre e torna a apertar os dedos na haste; levanta o calcanhar direito e enterra-o no 61 |
| `walk-loop` | 1–31 | 1,00 | sim | **1,12 m/s** | pé D apoia no 1, pé E no 16; chuço a prumo, 5 a 6 cm acima do chão |
| `run-loop` | 1–21 | 0,67 | sim | **2,40 m/s** | pé D apoia no 1, pé E no 11; chuço inclinado, ponta à frente e alta; a esquerda, de punho fechado, serra o ar |
| `attack` | 1–46 | 1,50 | não | 0 | o pé D vai 31 cm para trás e o chuço deita-se; **segura do 8 ao 17 (0,23 a 0,53 s)**; o pé E bate no mesmo sítio; **acerta no 21 (0,667 s)**, trava até o 25; o pé D vem à frente (28 a 35) e o chuço crava-se no 38 |
| `hit` | 1–12 | 0,37 | não | 0 (**nenhum pé mexe**) | ombro esquerdo para trás e queixo encolhido no 3; no 5 já olha para quem bateu |
| `alert` | 1–34 | 1,10 | não | 0 | a cabeça sobe até o 4 (0,10 s); os pés abrem 6 cm cada um e batem (8 e 12); **chuço atravessado no 13 (0,40 s), seguro até o 23 (0,73 s)**; crava no 30 |
| `death` | 1–64 | 2,10 | não, segure o fim | 0 | dobra-se sobre a haste (1 a 8), não recua; a mão E larga a barriga e **ampara-se no chão no 23, sentado no 24 (0,77 s)**; larga o chuço do 24 ao 27; **costas no 35 (1,13 s), gorro no 39 (1,27 s)**; o chuço bate no 42 e ressalta; joelho D sobre a coxa E no 46; parado do 57 em diante |

- **Aviso do `attack`:** 0,30 s seguros, a ponta a 1 m do chão e o corpo torcido 33° atrás dela. Não congela: a bacia recua mais 3 cm. A ponta espera a 0,69 m à frente e **corre 73 cm** até o acerto, em 4 quadros (17 a 21). Para segurar mais, pare no **13 (0,40 s)**.
- **Alcance do `attack`: 1,42 m** à frente da raiz no 21, a 1,12 m de altura e ao centro (x −1 cm); 1,44 m no 22.
- **Dano do `attack`:** quadros **20 a 22 (0,63 a 0,70 s)**: 1,20 m, 1,42 m, 1,44 m. Cancelável até o 17 e do 28 em diante. Do 8 ao 24 o jogo pode ignorar empurrões. A bacia avança 32 cm do 17 ao 21.
- **Contorno contra o quadro 1**, a 42°, na leve, das oito direções: `attack` 64 a 137%, `alert` 49 a 58%, `hit` 25 a 41%.
- **`alert`:** a barra tem 1,78 m e vai de x −0,94 a +0,82; a ponta fica a 1,35 m de altura.
- **`death`:** o corpo ocupa 1,34 × 1,89 m com os braços abertos, 2,63 × 1,89 m com o chuço. O ponto mais alto, o joelho direito, fica a 39 cm. Sem sangue.

## Sons
| Ação | Quadro |
|---|---|
| `idle-loop` | calcanhar no 61 |
| `walk-loop` | passos no 1 e no 16 |
| `run-loop` | passos no 1 e no 11 |
| `attack` | pé D no 7; haste a correr na mão no 19; pé E e golpe no 21; pé D no 35; chuço no chão no 38 |
| `hit` | golpe no 2 |
| `alert` | pé D no 8; pé E no 12; chuço no chão no 30 |
| `death` | golpe no 2; mão no 22 e corpo no 24; costas no 35; gorro (ferro) no 39; chuço no 42, mais baixo no 48 |

## Medidas
Pior quadro, em mm, cheia / leve.

| Ação | Pé patina, por quadro | Mão à haste | Emenda |
|---|---|---|---|
| `idle-loop` | 0,6 / 1,7 | 0,2 / 1,6 | 0,0 |
| `walk-loop` | 0,5 / 2,6 | 0,2 / 0,3 | 0,0 |
| `run-loop` | 0,8 / 2,5 | 0,4 / 0,5 | 0,0 |
| `attack` | 6,9 (pivô do pé de trás, calcanhar no ar) | 0,5 / 1,4 | 0,0 nas duas pontas |
| `hit` | 0,0 | 0,3 / 0,5 | 0,0 nas duas pontas |
| `alert` | 0,0 | 0,6 / 1,5 | 1,6 no começo, 0,0 no fim |
| `death` | — | 0,4 / 0,7 até largar | 2,0 no começo |

- **Haste ao gibão:** 48 no `attack` (19); 74 ou mais nas outras. Nunca entra no corpo nem na roupa. À cabeça, 105 ou mais.
- **Perna fora do gibão:** 0 nas seis ações em pé, nas duas versões. Na `death` a régua acusa a dobra da virilha (até 77, sentado), onde o pano grosso se amassa em si mesmo; a folha pousa na coxa.
- **Chão:** nada entra mais de 1 mm, menos na `death`: mão E até 5 / 7, gibão 6 / 4 (29).
- **Pouso na `death`:** sentado (24 a 28), o gibão dobrado debaixo dele fica a 1 cm ou menos do chão. No fim, altura do ponto mais baixo, cheia / leve: cabeça 5 / 6, costas 6 / 9, bacia 13 / 15, cotovelos 4 / 6, mãos 2 / 3, pé D 1 / 2, pé E 1 / 7, chuço 0.
- **Corpo contra corpo na `death`:** a manga esquerda aperta a coxa até 26 (24 a 26); o joelho direito, pousado, aperta a coxa esquerda 33.
- **Braços** (`comum/bracos.py`): dentro do alcance humano em todos os quadros, menos dois avisos: na `death`, o cotovelo esquerdo pousa à altura do ombro, que é o chão; no `alert`, a esquerda larga a haste com 31° de um quadro para o outro no 25 (limite 30).

## Pano
A barra (`sec_barra_*`) só roda na anca. Em pé: a frente sobe com a coxa que avança, as costas com a que recua, e a folha cai depois dela, com peso (`barra`). Na `death`: vai com a coxa até ele se sentar, desce até tocar nela, e do 41 em diante cai com o próprio peso até encostar nas pernas ou no chão (`barra_cai`); a folha direita acaba pousada na coxa. As pontas da faixa são um pêndulo que não entra no chão nem, em pé, no gibão mais de 6 mm (1 quadro do `attack`).

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | o chuço; na `death` solta-se do 24 ao 27 |
| `sec_barra_FE`, `sec_barra_FD`, `sec_barra_TE`, `sec_barra_TD` | `mixamorig:Hips` | frente e costas do gibão, esquerda e direita; só rotação |
| `sec_faixa` | `mixamorig:Hips` | as duas pontas da faixa |

Os pesos são os do Modelador (até 4 ossos por vértice). Física de mola é opcional, e só por cima dos três ciclos; nunca em `sec_arma`. Valores de partida, não testados numa engine:

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_barra_*` | 2,5 / 0,7 / 0,4 / 0,06 | 0,35 / 0,1 / 0,7 / 0,3 |
| `sec_faixa` | 1,0 / 0,4 / 0,8 / 0,02 | 0,2 / 0,08 / 0,3 / 0,3 |

## Limites conhecidos
- **`attack` de frente:** a 42° a haste vem para a câmera e encurta. Lê-se pelo mergulho do corpo, pelo pé de trás e pela ponta que aparece abaixo da barra; dos lados e das diagonais o golpe é muito mais claro.
- **`attack` de costas:** o corpo tapa as mãos; vê-se a haste recuar e a ponta sair por cima do ombro direito.
- **`attack`, cotovelo direito:** no acerto (21 a 23) fica para trás e só 5 a 8 cm abaixo do ombro, junto ao corpo: é a mão que empurra a haste. De perto, do lado do chuço, parece alto.
- **`hit`:** é o mais discreto, de propósito: ele não cede terreno. Some com clarão ou som do jogo.
- **Virilha:** com a coxa muito alta (corrida, 5 a 7) aparece uma risca escura de 1 a 2 cm na dobra do gibão, de perto. A 14 m é um pixel.
- **`death`, sentado:** entre as folhas abertas vê-se o fundilho da calça e o avesso das folhas de trás, pousadas no chão.
- **`death`, pano:** é um pouso calculado por folha, não uma simulação; a mão esquerda aperta o gibão até 26 mm no 4, ao agarrar a barriga, e as pontas da faixa, espremidas entre ele e o chão, entram até 28 mm no gibão (25 a 27).
- Não há osso de olho: o olhar é a cabeça.

## Tocar
Os `sec_*` já trazem o balanço gravado. A leve foi vista em three.js; não testei dentro do Godot nem do Unity. Não filtre os canais `sec_*` na importação: sem eles a barra sai do lugar e o chuço fica na mão do morto.
- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Desligue *Remove Immutable Tracks*. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`; a `death` começa nela. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.
- **Em grupo**: comece cada um num ponto diferente do `idle-loop`.

## O que se perde no Mixamo
O `garcia-barreiro_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, barra, faixa e chuço vão presos ao osso-pai. As sete ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: caminho absoluto da pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/garcia-barreiro/animacao.py   DESTINO=personagens/garcia-barreiro
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM bracos $TRAB
python3 $ANIM saltos $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM contorno $TRAB hit attack alert
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/garcia-barreiro
```
- Só uma ação mudou: o nome dela no fim de `resolver`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- `SEM_PANO=1` no ambiente salta os panos: serve para ver o corpo depressa. Tire-a antes de resolver a valer.
- Refazer o modelo apaga as ações: corra depois `materiais.py aplicar` e `exportar`.
- O `exportar` acaba com o `acerto_uv.py`. Para o correr sozinho sobre arquivos prontos: `python3 $DESTINO/acerto_uv.py $DESTINO`.

As prévias em `animacoes/` sem sufixo são vistas do lado do chuço; as com `_alto`, a 42°. `animacoes/quadros_42.png` tem os quadros-chave das sete ações na leve; `rig_teste.png`, as poses-chave.
