# Elvira Moreiras: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (60 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.
A malha é a aprovada, menos num sítio: a saia debaixo do avental (ver *Avental por cima da saia*). Ossos, UV, materiais, imagens e tudo o resto conferem com os de antes das ações.
`_leve.glb`: 4 818 triângulos, 907 KB com as sete ações. Cheia: 16 164 triângulos.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–80 | 2,63 | sim | 0 | alerta, não varre: a cabeça espreita 34° para a esquerda dela do 14 ao 27 e 16° para a direita do 33 ao 47; levanta a vassoura 4 cm e bate-a a prumo no **52 a 54** |
| `walk-loop` | 1–25 | 0,80 | sim | **1,11 m/s** | pé D apoia no 1, pé E no 13; vassoura na direita, molho no alto atrás do ombro; a esquerda balança |
| `run-loop` | 1–19 | 0,60 | sim | **2,27 m/s** | pé D apoia no 1, pé E no 10; tronco à frente, esquerda de punho fechado a bombear; é corrida de fuga |
| `attack` | 1–46 | 1,50 | não | 0 (a bacia avança 25 cm e volta) | o molho sobe à direita e o pé D recua (1 a 7); arma no **8 (0,23 s)**; **segura do 8 ao 16 (0,23 a 0,50 s) a carregar**; o pé D entra e a giesta cruza a cara do outro; **acerta no 20 (0,63 s)**; a mão esquerda larga o cabo no 18, abre para o lado, abaixo do ombro, e volta a pegar no 35; remata à esquerda (21 a 25) e recolhe em dois passos (26 a 46) |
| `hit` | 1–15 | 0,47 | não | 0 (pé D recua 165 mm e volta) | cabeça e peito vão para trás e para a esquerda, **máximo no 4 a 5 (0,10 a 0,13 s)**; não larga a vassoura |
| `alert` | 1–37 | 1,20 | não | 0 | **a cabeça vira para ti até o 4 (0,10 s)** e a rodilha salta 15 mm; ergue a vassoura a prumo e grita com a mão E aberta ao canto da boca, **pose no 13 (0,40 s)**; sacode o molho duas vezes até o 23 (0,73 s); volta |
| `death` | 1–66 | 2,17 | não, segure o fim | 0 | dobra-se para a esquerda; as mãos abrem (E no 2, D no 5); a vassoura cai à frente e à direita, **no chão no 19**; joelho E no 17, D no 20; a rodilha salta no 21, bate no 31, rola até o 43 e tomba no 50; **deitada sobre o lado esquerdo no 37 (1,20 s)**; a mão E, fechada, bate no chão no **44** e no **52**; parado do 53 em diante |

- **Aviso do `attack`:** a pose armada dura 0,27 s, do 8 ao 16, e do 8 ao golpe vão 0,40 s; o molho já vai no ar, à direita dela, desde o 5. Não congela: a bacia baixa 15 mm, a cabeça recua mais 3 cm e o molho 11 cm. Contra o quadro 1, a 42°, na leve, o contorno muda 58 a 60% de frente, 61 a 79% dos lados e 58 a 59% de costas. Para segurar mais, pare no **12 (0,37 s)**.
- **Dano do `attack`:** quadros **19 a 21 (0,60 a 0,67 s)**. O molho vem da direita dela para a esquerda: chega a 1,37 m à frente no 19, a 1,47 m de altura; **1,55 m no 20, a 1,38 m**; 1,58 m no 21, a 1,29 m. Varre de 60 cm à direita a 57 cm à esquerda. Cancelável até o 16 (ainda não bateu) e do 30 (0,97 s) em diante.
- **`hit`:** a 42°, na leve, muda 40% de frente, 67 e 69% de lado, 39% de costas, 71 e 45% nas diagonais. A cabeça anda 306 mm. No 3 (0,07 s) já passa dos 25%.
- **`alert`:** 42% de frente, 48 e 53% de lado, 44% de costas. A vassoura sobe a prumo, com o molho a 2,28 m, e a mão está na boca; no golpe, vai atrás do ombro e atravessa. Do 23 em diante pode emendar em `run-loop`, com mistura de 0,15 s.
- **`death`:** o corpo ocupa cerca de 1,71 × 0,76 m, e o ponto mais alto fica a 44 cm. A vassoura para à frente e à direita, com o molho a uns 2,5 m do ponto de origem; a rodilha, 1,04 m à frente. Sem sangue. A 42° só se veem meias e sapatos.

## Sons
| Ação | Quadro |
|---|---|
| `idle-loop` | giesta no chão no 54 |
| `walk-loop` | passos no 1 e no 13; saia no 7 e no 18 |
| `run-loop` | passos no 1 e no 10; saia no 3 e no 11 |
| `attack` | sola no 6; giesta a cortar o ar no 18; golpe no 20; passos no 32 e no 42 |
| `hit` | golpe no 2; pé no 5 |
| `alert` | grito do 13 ao 23; giesta a sacudir no 16 e no 20 |
| `death` | golpe no 2; joelhos no 17 e no 20; vassoura no 19; rodilha no 31 e no 50; corpo no 37; punho no 44 e no 52 |

## Medidas

Pior quadro, em mm, cheia / leve.

| Ação | Pé patina (até 2) | Mão ao cabo | Vassoura dentro do corpo ou da roupa | Emenda |
|---|---|---|---|---|
| `idle-loop` | 0,0 | 0,3 / 0,9 | não | 0,0 |
| `walk-loop` | 0,0 | 0,1 / 0,6 | não | 0,0 |
| `run-loop` | 0,0 | 0,1 / 0,3 | não | 0,0 |
| `attack` | 1,7 | 0,3 / 0,7 | não | 0,0 nas duas pontas |
| `hit` | 0,0 | 0,1 / 1,0 | não | 0,0 nas duas pontas |
| `alert` | 0,0 | 0,2 / 1,2 | não | 0,0 nas duas pontas |
| `death` | — | 0,1 / 0,4 até largar | não | 0,0 no começo |

No `attack`, os 1,7 mm são por quadro, com o pé a rodar na sola; o apoio inteiro soma 5,2 mm. Fora da `death`, nada desce abaixo do chão, e o molho pousado fica 4 mm acima dele. A rodilha nunca toca no cabo.
Mangas e mãos apertam a roupa até 6 / 5 mm, e 20 / 13 mm no `hit`, no 5, quando o braço encosta ao peito.

Passo por quadro (mm, entre parênteses o quadro):

| Ação | Bacia | Joelhos | Pés | Mão D | Cabeça | Rodilha |
|---|---|---|---|---|---|---|
| `walk-loop` | 6 | 66 | 91 | 10 | 9 | 12 |
| `run-loop` | 13 | 73 | 99 | 21 | 23 | 33 |
| `attack` | 98 (17) | 162 (17) | 162 (17) | 323 (18) | 168 (18) | 188 (18) |
| `hit` | 43 (3) | 76 (3) | 78 (3) | 40 (2) | 130 (2) | 218 (2) |
| `alert` | 23 (2) | 15 | 0 | 99 (11) | 75 (2) | 125 (2) |
| `death` | 166 (24) | 156 (14) | 110 (25) | 208 (24) | 204 (24) | 183 (30) |

Pouso no fim da `death` (mm entre o chão e o ponto mais baixo, na leve): mão E 6, mão D 4, manga E −7, meia E 12, meia D 25, sapato E 2, sapato D 25, saia −12, avental −10, vassoura 2 (leque e ponta do cabo), rodilha 0. A cabeça assenta no braço esquerdo, a 20 mm da manga (6 na cheia).
Durante a queda a barra da saia entra até 28 mm no chão na cheia (37) e 23 na leve (15), e os sapatos 13 mm no 26.

Braços (`comum/bracos.py`): ombro, cotovelo e punho dentro do alcance humano em todos os quadros das sete ações, e nenhuma junta muda de giro mais de 30° entre quadros vizinhos.
Braço esquerdo solto no `attack` (20 a 32): cotovelo 13 a 16 cm abaixo do ombro, pulso a 11° ou menos, dobra de 26 a 34° entre o 21 e o 28. O cabo passa a 19 mm ou mais da manga.

## Avental por cima da saia
O avental e a saia são duas malhas com pregas diferentes; ao dobrar, a saia furava o avental. O `exportar` acerta-as antes de gravar (`acerta_avental`, em `animacao.py`), nas duas versões:

| | Leve | Cheia |
|---|---:|---:|
| Triângulos da saia tirados, tapados a mais de 60 mm das ourelas e da barra do avental (junto à cinta, até à fita) | 56 | 180 |
| Triângulos no ficheiro, antes e agora | 4 874 → 4 818 | 16 344 → 16 164 |
| Vértices do avental que levam os pesos da saia por baixo (na ourela mantêm os seus; mistura em 60 mm) | 267 | 544 |
| Vértices da saia tapada recuados até 18 mm para dentro | 66 | 182 |
| Pior furo a 42°, em 8 azimutes (cm² de saia à vista): antes, agora | 69, 15 | 81, 19 |

O avental não muda de forma. No fim da `death`, deitada, não se vê vão de nenhum dos oito azimutes, nem à volta da ourela.
O `modelo.py` não sabe disto: se refizer o modelo, corra o `exportar` e o acerto volta a entrar.

## Fraco ou simplificado
- **Avental, nos passos largos:** podem sobrar um ou dois píxeis de saia na ourela, em quadros soltos.
- **Barra da saia, na leve:** o avesso passa pela saia num ponto escuro de uns 4 cm, de costas, no `attack` 18 e 19 (0,07 s; quase nada no 20). Já vinha de antes do acerto do avental.
- **`death`, saia:** até aos joelhos é simulação de pano; do tombo em diante é um pouso calculado, que põe a barra no chão por fora das pernas, sem a virar do avesso. Junto à anca, do lado tapado, a orla fica 26 mm abaixo do chão na cheia e 12 na leve. O verso do pano à vista a 42°, na leve, fica por 8 a 34 píxeis no fim, junto à barra, e até 57 no 34 (0,1 s).
- **`death`, vassoura e rodilha:** o voo é um arco até ao ponto de repouso, não uma simulação de choque.
- **`idle-loop`:** discreto; de costas quase só se vê a cabeça virar.
- **`hit`, no 5:** o braço esquerdo aperta o colete, por dentro da manga.
- Não há osso de boca nem de olhos: o grito do `alert` lê-se pela mão, e o olhar é a cabeça.
- **Diferenças para o design:**
  - `attack` com 46 quadros e acerto no 20, em vez de 42 e 14 a 15, para a pose armada durar. A arma vai para trás do ombro direito, e não ao lado do corpo, que de cima parecia varrer.
  - `idle-loop` sem as duas varridelas: o pedido diz que não varre.
  - `walk-loop` com 25 quadros em vez de 27; `hit` com 15 em vez de 14; `alert` com 37 em vez de 34.
  - Na `death`, a vassoura cai à frente e à direita e a rodilha para 1,04 m à frente, para não ficarem debaixo dela.
  - Os números das ações no `design.json` e no `design.md` são os entregues.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a vassoura: presa à mão; só se solta na `death`, no 5 |
| `sec_rodilha` | `mixamorig:Head` | a rodilha: assenta na cabeça, salta 15 mm no `alert`, cai na `death` no 21 |
| `sec_saia_FE`, `sec_saia_FD`, `sec_saia_F`, `sec_saia_T` | `mixamorig:Hips` | saia e avental: frente esquerda, frente direita, meio e costas |
| `sec_saia_FF`, `sec_saia_TT` | `sec_saia_F`, `sec_saia_T` | metade de baixo da frente e das costas: a barra chega atrasada |

Os pesos são os do Modelador (até 4 ossos por vértice), menos os do avental, que leva os da saia por baixo.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_arma` nem em `sec_rodilha`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 1,6 / 0,6 / 0,6 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com `sec_saia_FE`, `FD`, `F` e `T` como raízes e as coxas como *Capsule Collider*; *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. As ações da leve foram vistas em three.js; não testei os ficheiros dentro do Godot nem do Unity.
Todo `sec_*` tem canais gravados nas sete ações. Não os filtre na importação: sem eles a saia sai do lugar e a vassoura fica na mão da morta. Na `death` a saia também usa escala: não a descarte.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos três `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`, e a `death` começa nela. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.
- **Em grupo**: comece cada uma num ponto diferente do `idle-loop`, para não baterem a vassoura ao mesmo tempo.

## O que se perde no Mixamo
O `elvira-moreiras_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação, como o dos outros personagens. Lá, saia, rodilha e vassoura vão presas ao osso-pai: sem balanço e sem caírem. As sete ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/elvira-moreiras/animacao.py   DESTINO=personagens/elvira-moreiras
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM bracos $TRAB
python3 $ANIM saltos $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM contorno $TRAB hit attack alert
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/elvira-moreiras
```
- Só uma ação mudou: o nome dela no fim de `resolver`, `saltos` e `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- A variável `SEM_PANO` no ambiente, com qualquer valor, salta os panos: serve para ver o corpo depressa. Tire-a (`unset`) antes de resolver a valer.
- Refazer o modelo apaga as ações: corra depois `materiais.py aplicar` e `exportar`.

As prévias sem sufixo são vistas de lado; as com `_alto`, a 42°, a câmera do jogo. `animacoes/quadros_42.png` tem os quadros-chave das sete ações na leve, a 42°, de frente, a 45°, de lado e de costas; `rig_teste.png` tem as poses-chave. Nos GIFs, o preto na roupa é o verso do pano, que a prévia pinta de propósito; no jogo tem a cor da lã. O material é de duas faces: na Unity, ligue-as (*Render Face: Both*).
