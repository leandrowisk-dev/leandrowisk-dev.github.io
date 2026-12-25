# Dórdia Salgueiro: animação

Nove ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (63 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro. Todas ficam no lugar.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–110 | 3,63 | sim | 0 | respira fundo, palmas para cima, vela nivelada; do 50 ao 80 inclina a cabeça, a escutar um nome |
| `walk-loop` | 1–34 | 1,10 | sim | **0,80 m/s** | pé D apoia no 1, pé E no 17; passo de 440 mm, cabeça e vela niveladas |
| `run-loop` | 1–20 | 0,63 | sim | **2,00 m/s** | pé E apoia no 11, pé D no 20 (= 1); a direita faz concha à volta da chama; véu para trás |
| `attack` | 1–37 | 1,20 | não | 0 (pé D avança 280 mm e volta) | **pose armada do 4,4 ao 13,7 (0,11 a 0,42 s: 0,31 s)**; o pé sai no 12,5; **acerta no 16 (0,50 s)**; segura até o 19 |
| `hit` | 1–16 | 0,50 | não | 0 | fecha-se em volta da vela no 4; a chama cai a 0,3 e volta |
| `alert` | 1–35 | 1,13 | não | 0 | **a cabeça vira de uma vez até o 5 (0,13 s)**; **vela acima da testa no 12 (0,37 s)**, a direita fecha-se nas tabuinhas; segura até o 22 (0,70 s) |
| `call-loop` | 1–46 | 1,50 | sim | 0 | braços abertos, véu em duas asas; diz um nome no 15 (0,47 s) e outro no 37 (1,20 s) |
| `call_end` | 1–30 | 0,97 | não | 0 | **o nome certo no 10 (0,30 s): é aí que o lacaio se apaga**; as mãos descem e as asas fecham no 17 a 20; levanta os olhos do 23 em diante |
| `death` | 1–74 | 2,43 | não, segure o fim | 0 | recua um passo e senta-se no 25; o véu enfuna do 19 ao 22 e cai, com a barra no chão no 24; pousa a vela no chão, à esquerda, no 36, com as costas da mão direita na coxa; deita-se, e as pernas esticam-se com a queda; rins no chão no 45, cabeça no 51, mãos no 52; a chama apaga no 58; parada do 63 em diante |

- **Aviso do `attack`:** a palma direita fica erguida junto ao ombro 0,31 s antes de arrancar. Para dar mais tempo, pare no **10 (0,30 s)** ou toque o 5–13 mais devagar.
- **Dano do `attack`:** quadros **15 a 17** (0,47 a 0,53 s). A palma chega a 0,82 m à frente do ponto de partida no 16 e a 0,85 m no 17, a 1,32 m do chão. Um corpo parado a 0,9 m leva o empurrão no peito. Cancelável do 22 em diante.
- **`alert`** é "ela viu-te e avisa os outros": a luz sobe, os olhos ficam no inimigo. Do 12 em diante pode emendar em `call-loop` ou `run-loop`, com mistura de 0,15 a 0,20 s.
- **O chamado:** uma volta do `call-loop` mais o `call_end` dão 2,47 s, o tempo do jogo hoje. O `call-loop` corta em qualquer quadro (`hit`, mistura de 0,06 s); o `call_end` começa na pose do quadro 1 dele: espere o fim da volta e emende sem mistura, ou misture 0,10 a 0,15 s.
  Entre do `idle-loop` com mistura de 0,20 s. Nenhuma luz, partícula ou fio sai dela.
- **`death`:** o corpo com o véu ocupa 1,36 × 1,68 m; ponto mais alto, 27 cm (o véu por cima dos antebraços). A vela é presa ao osso `sec_prato`; do 37 em diante o fundo do prato está a 1 mm do chão (a origem do osso é a palma, 12 mm acima do fundo). Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Perna pela saia | Ombro ou manga pelo véu | Chama ao véu (pelo menos 90) | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 | 0 / 0 | 0 / 0 | 127 / 129 | 0,0 |
| `walk-loop` | 3,6 num quadro só, ao tirar o pé | 6 / 8 | 1,5 / 0 | 120 / 114 | 0,0 |
| `run-loop` | 0,1 | 24 / 24 | 0 / 0 | 126 / 115 | 0,0 |
| `attack` | 0,1 | 12 / 10 | 18 / 5, a manga que sai pela beira no 15 e 16 | 101 / 90 | 0,2 |
| `hit` | 0,0 | 0 / 0 | 5 num ponto, no 11 / 0 | 133 / 133 | 0,2 |
| `alert` | 0,1 | 0 / 0 | 9 no 20, 14 no 8; de frente e de perto vê-se um ponto de 3 a 6 cm² na cheia | 133 / 132 | 0,2 |
| `call-loop` | 0,0 | 0 / 0 | 0 fora da nuca | 178 / 156 | 0,0 |
| `call_end` | 0,0 | 0 / 0 | 0 fora da nuca | 130 / 128 | 0,0 |
| `death` | os calcanhares escorregam 40 a 50 mm ao deitar (41 a 54), de propósito | à vista, nada do 21 em diante; 22 / 16 no 19, ao sentar-se | ver abaixo | 98 / 100 | 0,0 no começo |

No `call-loop` e no `call_end`, na cheia, um vértice da gola fica 25 mm para dentro de uma dobra do véu, na nuca: não se vê.
A chama passa a 73 mm do vestido na `death` (37) e a 81 mm no `attack` (17): é lã, não o linho do véu.

Pouso no fim da `death` (mm, cheia / leve): véu de −1 a 266, com a dobra por cima dos antebraços; nenhuma parte dele entra no chão. A bacia afunda a lã da saia 38 / 11 mm, por baixo dela; as costas das mãos entram 0 / 0 e as mangas 19 / 17, no apoio. Do 63 em diante nada anda mais de 1 mm por quadro.

Véu com ela sentada, do 25 ao 42 (cheia / leve): barra a 6 a 34 mm do chão na mediana e até 63 / 46 mm no pior ponto (a ponta da frente, à esquerda); asas sempre abaixo do alto do ombro vestido, 33 / 38 mm abaixo no quadro mais apertado (35). Véu dentro do chão, no máximo em toda a ação: 8 / 3 mm nas chaves e 12 / 11 mm a meio delas (42 para 43), que é o que um jogo a 60 quadros mostra.

Saia no corpo caído: nenhuma perna a furar o pano, do 21 ao 74, vista de oito lados a 42° e a 52°, nas duas versões. A barra da frente pousa a 167 / 161 mm, 40 mm acima das canelas.

Braços (`comum/bracos.py`): a palma para cima, que é a pose do desenho, pede o antebraço rodado a 95 a 110° (o limite da régua é 85°); no `call_end`, até 121° no 12, ao baixar as mãos. No `alert`, o punho da vela dobra 80° (limite 75°) no 24 e 25. No `attack`, a palma direita gira 55° num quadro ao armar (3) e o cotovelo estica 49° num quadro no golpe (15).

Fraco ou simplificado:
- `run-loop`, 11 a 13: a ponta de trás da barra da saia, à direita, vira e mostra o forro escuro. Do outro lado, no 3 a 5, menos.
- `run-loop`: a barra de trás da saia abre-se entre as pernas e a canela passa por ela até 24 mm; o véu tapa o alto, vê-se só de costas e de perto.
- Dobras do véu junto ao pescoço (`call-loop`, `attack` no 15 a 18): ficam vincos escuros de 1 a 3 cm, por trás do ombro. O material tem de continuar com as duas faces (*double sided*), como vem no arquivo. No `alert`, o risco escuro junto ao pescoço, do lado do braço erguido, foi fechado: a beira esquerda deita 21° para trás. Do 12 ao 22 ainda se vê forro por trás do ombro, de costas.
- `death`, 24 a 47: um osso só não dobra o pano no chão. O que sobra do véu encolhe-se na altura (escala dos `sec_veu_E/D`), e a barra bordada vê-se mais baixa. No 42, uns restos da manga ainda aparecem no véu, junto aos ombros (22 cm² na cheia, 5 na leve, só nesse quadro).
- `death`, 34 a 36: as últimas tabuinhas do colar entram na barra da saia.
- `death`, 21 ao fim: dos lados da saia, junto à barra, vê-se o forro em faixas escuras.
- `attack`, 17 e 18: o colar, no balanço, passa pela beira do prato. Na `death`, 18 a 33, com as tabuinhas pousadas no regaço, o cordão do colar passa pelo prato.
- A saia tem quatro ossos e o véu quatro: dobram em panos largos, sem vincos miúdos. Não há osso de olho: o olhar é a cabeça. Ela canta com a cabeça e o peito; a boca não mexe.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_FE`, `sec_saia_FD`, `sec_saia_F`, `sec_saia_T` | `mixamorig:Hips` | saia: esquerda, direita, meio da frente e costas; simulada contra as pernas |
| `sec_veu_T1` → `sec_veu_T2` | `mixamorig:Spine2` | meio das costas do véu, metade de cima e metade de baixo |
| `sec_veu_E`, `sec_veu_D` | `mixamorig:Spine2` | os lados do véu: seguem os antebraços, são as asas do chamado |
| `sec_colar` | `mixamorig:Spine2` | o colar de tabuinhas pende a prumo; na `death` pousa no regaço e no peito |
| `sec_prato` | `mixamorig:LeftHand` | o prato da vela, sempre nivelado; na `death` fica no chão |
| `sec_chama` | `sec_prato` | a chama: treme, foge do movimento, encolhe no `hit` e apaga-se (escala) na `death` |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue nas outras ações, e nunca ponha mola em `sec_prato` e `sec_chama`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 1,8 / 0,6 / 0,5 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_veu_T1`, `sec_veu_T2` | 1,2 / 0,5 / 0,4 / 0,05 | 0,25 / 0,08 / 0,4 / 0,2 |
| `sec_veu_E`, `sec_veu_D` | 2,0 / 0,6 / 0,3 / 0,04 | 0,3 / 0,1 / 0,6 / 0,3 |
| `sec_colar` | 0,5 / 0,3 / 1,0 / 0,02 | 0,15 / 0,05 / 0,1 / 0 |

No Unity com Magica Cloth 2: *BoneCloth* com os `sec_saia_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js.
Todo `sec_*` tem giro, posição e escala gravados nas nove ações. Não filtre esses canais na importação: sem eles a vela sai da mão e o véu fura o ombro.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`. O chamado: `anim.play("call-loop", 0.2)`, e no fim da volta `anim.play("call_end", 0)`.
- **Unity**: use o `.fbx` com *Rig = Generic*. Marque *Loop Time* nos quatro `-loop`. Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a vela não fica nivelada nem vai ao chão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert`, `call_end` e `death`, `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`; o `call_end` acaba nela. Ao acabar, emende sem mistura. Para cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `dordia-salgueiro_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia, véu, colar, prato e chama vão presos ao osso-pai: sem balanço, e a vela inclina-se com a mão. As nove ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório. `TRAB`: pasta de trabalho vazia, fora do git; `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py` grava; `TMP_IMG`: rascunho das imagens.

```
ANIM=personagens/dordia-salgueiro/animacao.py   DESTINO=personagens/dordia-salgueiro
python3 personagens/dordia-salgueiro/modelo.py          # só se a malha mudou; depois, materiais.py aplicar
python3 $ANIM base $TRAB
OMP_NUM_THREADS=1 python3 $ANIM resolver $TRAB          # com mais de uma linha de cálculo fica bem mais lento
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/dordia-salgueiro
```
- Só uma ação mudou: o nome dela no fim de `resolver` e de `medir`. Se foi o `idle-loop`, resolva todas: as outras saem dele.
- Os braços são conta direta (`comum/maos_livres.py`): cada chave diz onde fica a palma, para onde vão os dedos e o cotovelo. O véu segue as regras do `modelo.md`; `por_cima` afasta as asas o mínimo para o ombro ficar por dentro. Na `death`, `assenta_veu` põe a barra no chão e as asas abaixo do ombro, quadro a quadro; `cobre_pernas` põe a lã por cima dos joelhos, `sossega` pára a saia com o corpo, e `beiras_a_60` trata a viragem das asas do 40 ao 44, chaves e meios.

As prévias com `_alto` são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
