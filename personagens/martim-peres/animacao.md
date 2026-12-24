# Martim Peres: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (59 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–113 | 3,73 | sim | 0 | vara no vento: verga para o lado e para a frente; olha para trás, para a porta, 54–72 |
| `walk-loop` | 1–37 | 1,20 | sim | **0,98 m/s** | pé D apoia no 1, pé E no 19; joelho sempre dobrado, forcado apontado para a frente |
| `run-loop` | 1–25 | 0,80 | sim | **2,35 m/s** | pé D apoia no 1, pé E no 13 |
| `attack` | 1–44 | 1,43 | não | 0 (pé E avança 46 cm e volta) | arma com o tronco: quadril e ombros giram para trás e a mão D vem ao quadril 1–8; segura no 9; investe 10–12; **acerta no 13 (0,40 s)**; arranca 16–20; guarda 21–28; volta 29–44; cancelável do 21 |
| `hit` | 1–16 | 0,50 | não | 0 | verga para trás à altura do peito, o cabo sobe para aparar 3–8 |
| `alert` | 1–37 | 1,20 | não | 0 | avistou-o: susto no 4–5 (ombros sobem, o chapéu pula 4 cm) e o pé D recua 25 cm; **pose forte no 13**, de forcado baixado para o inimigo; segura até o 22; volta 23–37 |
| `death` | 1–80 | 2,63 | não, segure o fim | 0 | larga a mão E no 3 e leva-a à barriga no 9; planta o forcado de pé à direita no 9 e desce por ele só com a mão D; joelho D no 17, joelho E no 22; o chapéu sai no 23, bate no 39 e para no 54; larga o cabo no 24, que tomba para fora e bate no 39; dobra-se sobre as coxas 36–49; tomba para a esquerda 50–61, o braço E corre no chão e fica estendido para lá da cabeça, a mão D cai ao lado do rosto no 66; termina meio de bruços, face à mostra; tudo parado do 71 |
| `work-loop` | 1–54 | 1,77 | sim | 0 | gesto do ofício: espeta baixo no 14, ergue o feno de lado 18–26, vira no 30 |

## `attack`: estocada ao peito
Alvo de pé, de 1,80 m. **Janela de dano: 12 a 15.** As pontas acertam a **1,38 a 1,51 m** de altura; no 13 estão a **1,94 m** à frente da
origem do personagem, 9 cm à esquerda dela. A mão direita empurra da altura do quadril; a esquerda guia o cabo e corre nele do 10 ao 13. A pontaria é reta para a frente (−Y no Blender, +Z no `.glb`).

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através da túnica (até 5) | Forcado no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,8 / 3,7 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,3 / 3,0 | 0,6 / 1,6 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,5 / 2,6 | 0,5 / 3,9 | 6 / 2, no 17 | não | 0,0 |
| `attack` | 0,9 / 7,5 | 0,8 / 2,8 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,4 / 3,4 em 1 quadro | 0 / 0 | não | 0,0 |
| `alert` | 0,3 / 0,5 | 0,6 / 2,8 | 0 / 0 | não | 0,0 |
| `death` | 0,0 até ajoelhar | 0,3 / 1,3 até largar | ver abaixo | não | 0,0 no começo |
| `work-loop` | 1,3 / 7,6 | 0,9 / 3,3 em 1 quadro | 0 / 0 | **o cabo corta a barra da frente à direita, até 49 / 29 mm, do 33 ao 35** | 0,0 |

O que sobra:
- `attack` e `work-loop`: os 7,5 mm da leve são a ponta do pé girando quando o calcanhar levanta; o pé inteiro não anda.
- `death`: ao ajoelhar, os joelhos escorregam até 6 mm; dobrado sobre as coxas (36–52), a raiz da coxa direita entra até 45 mm na aba da
  túnica, na dobra do quadril (55 no 62, já deitado); no fim, a manga direita entra 15 mm no chão, por baixo do braço.
- O avesso da túnica aparece em até 3 cm² nos ciclos e 13 na `death` (65). Os 10 a 12 cm² que a régua ainda dá ao `forro` são a boca dos sapatos, que é aberta.
- Não há osso de olho: o olhar é a cabeça.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py martim-peres [leve]`: mm entre o chão e o ponto mais baixo de cada parte, no `.glb`; negativo é dentro do chão):

| | cabeça | bacia | ombro E / D | cotovelo E / D | mão E / D | joelho E / D | pé E / D |
|---|---|---|---|---|---|---|---|
| cheia | **6** (era 160) | 8 | 10 / 40 | 9 / −3 | −1 / 13 | 2 / 1 | 3 / 2 |
| leve | **5** | 9 | 15 / 51 | 8 / 0 | −1 / 11 | 5 / 5 | 3 / 3 |

As costas ficam a 66: ele está de bruços sobre o lado esquerdo.

Pontas da fita (`sec_fita`), cheia e leve:

| Ação | Direção das pontas, a mais alta (° do horizonte) | Quadros no braço ou na manga | No cabo | Maior passo num quadro (mm) |
|---|---|---|---|---|
| `idle-loop` | −47 | 0 / 0 | 0 | 16 |
| `walk-loop` | −43 | 0 / 0 | 0 | 13 |
| `run-loop` | −46 | 0 / 0 | 0 | 31 |
| `attack` | −46 | 0 / 0 | 0 | 232, com a mão na estocada |
| `hit` | −46 | 0 / 0 | 0 | 69 |
| `alert` | −46 | 0 / 0 | 0 | 105 |
| `death` | +2 no 56 e 57, com o braço a rolar | 0 / 1 (no 2) | 0 | 157; parada do 71 ao 80 |
| `work-loop` | −47 | 0 / 0 | 23 a 28 | 192 |

Na `death`, com a mão na barriga, as pontas roçam a túnica do 8 ao 10 (na leve, também do 19 ao 23), e entram até 6 mm no chão no 53.

## Braços dentro do alcance humano
Mão presa ao cabo e nada atravessado não provam que a pose é possível. `python3 $ANIM bracos $TRAB` mede cada quadro no referencial do peito
(`comum/bracos.py`): braço cruzado até 45° além da frente; cotovelo até 75° acima do ombro e sempre abaixo dele com a mão baixa; giro do úmero de −80° a
90°; antebraço até 85°; punho de −75° a 80° na dobra e de −45° a 32° de lado; mão até 60° torcida sobre o antebraço; cotovelo fechado até 145°. Conta
também a junta que salta: mais de 30° de mudança de passo num quadro, ou mão que gira mais de 30° sobre o antebraço de um quadro para o outro. O que passa:

| Ação | Quadros fora |
|---|---|
| `walk-loop`, `run-loop` | nenhum |
| `idle-loop` | antebraço E 88° no 43 |
| `attack` | só o tranco do golpe: 37° (E, 13) e 34° (D, 15) |
| `hit`, `alert` | mão E gira 35° e 33° no susto (2 e 3); no `alert`, outra vez ao voltar (34) |
| `death` | tranco ao largar o cabo (E 3–4, 77° no 3; D 34° no 3); punho de lado E 49° (5), D 51° (4 e 26); a mão gira ao largar, E 34° (4) e D 36° (28 e 29); ombro D −95° (60–80), com a palma no chão ao lado do rosto |
| `work-loop` | punho de lado: E 52° (14 e 15), D 49° (13) |

A mão esquerda segura o cabo por baixo, com os dedos de um lado e o polegar fechado por cima (`polegares`, na ficha; no `attack` e no `alert`, a até 2 mm do cabo): com o braço da frente
quase esticado e o cabo a apontar para o inimigo, o antebraço não alcança a pega por cima.

## O que mudou em relação ao design
- `attack` deixou de ser o gesto do feno, que passou inteiro para `work-loop`.
- `death`: ajoelha primeiro a perna direita, a de trás. O chapéu cai por gravidade, e por isso não segue os quadros do design.
- `alert` segue o pedido de 24/12: já não ajeita o chapéu nem olha longe; os olhos não saem do inimigo.
- O forcado parado fica 25 a 35 mm mais perto do corpo, para o cotovelo esquerdo não travar.
- A frente alta da calça, sempre coberta, entra até 65 mm, e o verso dela vai junto (`calca_sob_a_tunica`, em `animacao.py`): com a coxa
  dobrada os dois saíam pela dobra do pano. Só posição de vértice: triângulos, UV e pesos não mudam. Vértices no `.glb`: 16561 na cheia e 5441 na leve.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_tunica_FE`, `sec_tunica_FD` | `mixamorig:Hips` | frente da barra: abre com a coxa, cai no colo na `death` |
| `sec_tunica_TE`, `sec_tunica_TD` | `mixamorig:Hips` | costas da barra: balança com atraso |
| `sec_fita` | `mixamorig:LeftForeArm` | pontas da fita: na pose o nó fica na face de cima do pulso; as pontas dão a volta por fora dele (o osso roda em torno do antebraço, com posição gravada) e pendem, com um balanço curto |
| `sec_chapeu` | `mixamorig:Head` | na cabeça, com um pouco de atraso; solto na `death` |
| `sec_arma` | `mixamorig:RightHand` | forcado: as duas mãos correm no cabo; solto na `death` |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida para lã, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma`, `sec_chapeu` nem `sec_fita`: a mola não sabe dar a volta ao pulso e poria as pontas dentro do braço.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_tunica_*` | 2,4 / 0,6 / 0,6 / 0,05 | 0,4 / 0,1 / 0,6 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_tunica_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,6 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Os arquivos foram reabertos no Blender; não foram testados dentro de Godot, Unity ou three.js.

Todo `sec_*` tem giro, posição e escala gravados em todas as ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação
da anterior. Não filtre esses canais na importação.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*
  (vem ligado), senão os canais parados dos `sec_*` somem. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `martim-peres.001|attack`; marque *Loop Time* nas que acabam em `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles, na `death` o chapéu e o forcado não caem.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Do alerta à luta**: do quadro 13 do `alert` (0,40 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `martim-peres_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, a túnica, a fita, o chapéu e o forcado vão presos ao osso-pai: sem balanço, e na morte nada cai.
As ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/martim-peres`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/martim-peres   DESTINO=personagens/martim-peres
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/martim-peres/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/martim-peres/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c martim-peres $v; done; done
# 3. só se a malha mudou: tabela nova do avesso do pano
rm personagens/martim-peres/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM casca $TRAB                               # grava acerto_casca.json; pede mais de 6 GB de memória livre
# 4. ações, já com a tabela
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM bracos $TRAB                              # cotovelo, ombro e punho dentro do alcance humano
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
# 5. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/martim-peres
python3 estudio/inspecionar_glb.py personagens/martim-peres leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5. Se foi o `idle-loop`, resolva
  todas: as outras saem dele.

`acerto_casca.json` recua no descanso o avesso da túnica, até 32 mm, para ele não furar a frente na dobra (`comum/casca.py`). As prévias com
`_alto` (`attack`, `alert` e `death`) são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
