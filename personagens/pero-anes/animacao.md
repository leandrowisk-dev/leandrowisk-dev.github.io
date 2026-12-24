# Pero Anes: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (60 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–91 | 3,00 | sim | 0 | conta os vizinhos: a cabeça vai para a esquerda (20–29) e para a direita (58–67), com um aceno em cada um; as costas respiram |
| `walk-loop` | 1–41 | 1,33 | sim | **0,66 m/s** | pé D apoia no 1, pé E no 21; bamboleio para o lado do joelho torto |
| `run-loop` | 1–25 | 0,80 | sim | **1,55 m/s** | trote miúdo; pé D apoia no 1, pé E no 13 |
| `attack` | 1–47 | 1,53 | não | 0 (pé E avança 30 cm, pé D 20, e voltam) | recolhe à direita 1–8; meio passo 9–13; o pau passa por cima da cabeça 13–16; **acerta no 17 (0,53 s)**; o peso o puxa um passo adiante 18–23; recompõe-se 24–47; cancelável do 30 |
| `hit` | 1–22 | 0,70 | não | 0 | a curva aumenta, o joelho E cede, o pé D recua 12 cm no 6; a cabeça baixa e volta a erguer-se |
| `alert` | 1–39 | 1,27 | não | 0 | avistou-o: o susto endireita-lhe as costas 4–5; a mão E larga o cabo no 3, o pé E abre 11 cm de lado; **pose forte no 13**: mangual erguido na direita, braço E aberto, barrando a passagem; segura até o 23; a mão volta ao cabo no 35 |
| `death` | 1–80 | 2,63 | não, segure o fim | 0 | tenta o passo atrás e o pé só arrasta 4–8; o cabo vira bengala no 13; desce agarrado e senta no 32; larga; o pau bate no chão no 45 e o cabo no 46; a mão E no alecrim 42–49, o queixo desce; escorrega para a esquerda 51–62; a nuca pousa no 67 e o braço D, que vem atrasado, no 68; a camisa arregaça até a cintura e para no 69; o corpo, no 73 |
| `work-loop` | 1–62 | 2,03 | sim | 0 | gesto do ofício: malha o cereal no chão, com o pau na horizontal no 17 e a ponta no chão no 19; recua um passo no compasso |

## `attack`: o pau na cabeça ou no ombro
Alvo de pé, de 1,80 m. **Janela de dano: 16 a 18.** No 17 o pau inteiro está na horizontal, entre **1,48 e 1,55 m** de altura, de **1,6 a 2,3 m** à
frente da origem do personagem. A ponta chega a 2,6 m de altura no 15. A mão esquerda não larga o cabo e corre nele.

## O mangual
O pau é um pêndulo com peso (0,54 m equivalentes, um balanço em 44 quadros), pendurado do elo: atrasa quando o cabo anda, bate no chão e não
atravessa o cabo nem as canelas (`comum/pendurado.py`). `sec_elo` e `sec_pirtigo` dobram metade cada um, até 80°, com o escorrego do couro gravado na
posição. Do 10 ao 25 do `attack`, do 10 ao 17 do `work-loop`, do 3 ao 27 do `alert` e em dois trechos da `death` ele é conduzido por poses-chave; no resto, só o peso.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através da camisa (até 5) | Mangual no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 0,7 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,1 / 0,6 | 0,1 / 0,5 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,1 / 0,8 | 0,3 / 1,6 | 3,9 em 1 quadro / 0 | não | 0,0 |
| `attack` | 0,1 / 0,6 | 0,6 / 1,7 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,1 / 1,3 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,1 / 1,4 | 0 / 0 | não | 0,0 |
| `death` | 0,0; o pé D arrasta 13 de propósito | 0,5 / 2,2 até largar | ver abaixo | o pé do cabo raspa a barra da frente no 6 | 0,0 no começo |
| `work-loop` | 0,1 / 0,7 | 0,7 / 1,5 | 0 / 0 | o cabo raspa a barra da frente no 14 e no 15 | 0,0 |

O que sobra:
- `death`: ao agachar, a frente da camisa sobe com as coxas e pousa nelas (17–31); vista a 52°, de frente e até 50° para cada lado, a calça à frente do pano não passa de 27 cm² do 17 ao 37 (chegava a 130); vista de lado, a 90°, chega a 48 no 34. De frente e à altura dele, do 20 ao 25, a parte alta da camisa dobra-se por cima da barra, entre as pernas, e a barra não se vê inteira. Escorregando de lado, o corpo afunda até 31 mm
  no chão (59) e a barra 45 (34), sempre do lado de baixo.
- `death`, ao tombar (`camisa_na_cintura`): a barra pousa inteira nas duas coxas no 60, sobe para a cintura até o 66 e fica assim, como camisa que arregaçou na queda. Na pose
  final a barra é contínua, sem pedaço solto na coxa nem talho perto da barra. A coxa direita, dobrada, fica à frente da barriga e esconde parte do pano: a 52°, de −50° a 50°,
  são 14 a 38 cm² na cheia (era 47 a 70) e 9 a 31 na leve (36 a 56). Na passagem, do 56 ao 66, vai a 70 na cheia e 66 na leve (64). Só baixa mais descendo o joelho direito; o pano já saiu da frente.
- O avesso da camisa aparece em manchas de até 17 cm² ao sentar, na `death`, e de até 40 (o lado de dentro das costas) ao rolar de lado (63); nas outras ações, até 5 cm².
- No fim da `death` a camisa entra até 17 mm no chão e as mangas até 11, sempre por baixo dele.
- A base do pescoço passa por dentro da gola da camisa já na T-pose (17 a 34 mm, coberta). O queixo não encosta nela em nenhuma ação.
- Pontas da touca (`sec_touca`): pendem do queixo com uma ida e volta e assentam; nunca acima do horizonte, e a partir do 72 da `death` andam menos de 4 mm por quadro. Entram na manga
  esquerda com o braço colado ao queixo (`attack` 17–19, até 26 mm; `death` 22–32 e 71–80, até 30) e na mão que tapa a boca (40 e 57–65, até 15); no
  queixo, até 16 mm no `attack` (9–19), 6 na `death` e menos de 1 no parado.
- Não há osso de olho: o olhar é a cabeça.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py pero-anes [leve]`: mm entre o chão e o ponto mais baixo de cada parte, no `.glb`; negativo é dentro do chão):

| | cabeça | costas | bacia | ombro E / D | cotovelo E / D | mão E / D | joelho E / D | pé E / D |
|---|---|---|---|---|---|---|---|---|
| cheia | **4** (era 100) | 8 | 5 | 17 / 79 | 1 / 4 | 1 / 6 | 1 / 1 | 4 / 2 |
| leve | **5** | 8 | 2 | 17 / 83 | 3 / 15 | 1 / 6 | 6 / 2 | 4 / 4 |

O ombro direito fica alto porque ele cai de lado, com o peito aberto para cima.

## Braços dentro do alcance humano
Mão presa ao cabo e nada atravessado não provam que a pose é possível. `python3 $ANIM bracos $TRAB` mede cada quadro no referencial do peito
(`comum/bracos.py`): braço cruzado até 45° além da frente; cotovelo até 75° acima do ombro e sempre abaixo dele com a mão baixa; giro do úmero de −80° a
90°; antebraço até 85°; punho de −75° a 80° na dobra e de −45° a 32° de lado; mão até 60° torcida sobre o antebraço; cotovelo fechado até 145°. Conta
também a junta que salta: mais de 30° de mudança de passo num quadro, ou mão que gira mais de 30° sobre o antebraço de um quadro para o outro. O que passa:

| Ação | Quadros fora |
|---|---|
| `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `work-loop` | nenhum |
| `alert` | mão E ao abrir: tranco de 33° no 7 |
| `death` | descendo agarrado ao cabo, ombro E 103° (20–26); mão E a caminho do alecrim, 38° de lado (38, 54–57) e giro de 42° (37); tranco de 40° no braço D (37) |

## O que mudou em relação ao design
- `attack` deixou de ser a pancada no chão, que passou inteira para `work-loop`, com a palma direita em (−200, −430, 790).
- `alert` segue o pedido de 24/12: já não toca no alecrim nem procura o filho; os olhos não saem do inimigo.
- Na `death` a mão esquerda sobe do cabo ao alecrim sem parar no colo, e o pau cai de lado, dobrado sobre o cabo.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_camisa_FE`, `sec_camisa_FD` | `mixamorig:Hips` | frente da camisa: pende adiante das coxas e abre com elas |
| `sec_camisa_TE`, `sec_camisa_TD` | `mixamorig:Hips` | costas da camisa |
| `sec_touca` | `mixamorig:Head` | pontas da touca: pêndulo de pano leve, que assenta depressa |
| `sec_arma` | `mixamorig:RightHand` | cabo do mangual; solto na `death` |
| `sec_elo` | `sec_arma` | argola de couro |
| `sec_pirtigo` | `sec_elo` | o pau que bate |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida para linho, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma`. Em `sec_elo` e `sec_pirtigo`, só se o jogo precisar do pau solto de verdade: aí use corpo rígido, com limite de 75° por junta.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_camisa_*` | 1,8 / 0,5 / 0,5 / 0,05 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_touca` | 0,8 / 0,4 / 0,8 / 0,01 | 0,2 / 0,05 / 0,2 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_camisa_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,5 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Os arquivos foram reabertos no Blender; não foram testados dentro de Godot, Unity ou three.js.

Todo `sec_*` tem giro, posição e escala gravados em todas as ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação
da anterior. Não filtre esses canais na importação.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*
  (vem ligado), senão os canais parados dos `sec_*` somem. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `pero-anes.001|attack`; marque *Loop Time* nas que acabam em `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles o pau do mangual não balança.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Do alerta à luta**: do quadro 13 do `alert` (0,40 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `pero-anes_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, a camisa, a touca e o mangual vão presos ao osso-pai: o pau fica esticado na ponta do cabo, como no descanso.
As ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/pero-anes`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/pero-anes   DESTINO=personagens/pero-anes
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/pero-anes/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/pero-anes/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c pero-anes $v; done; done
# 3. só se a malha mudou: tabela nova do avesso do pano
rm personagens/pero-anes/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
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
python3 estudio/inspecionar_glb.py personagens/pero-anes
python3 estudio/inspecionar_glb.py personagens/pero-anes leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5. Se foi o `idle-loop`, resolva
  todas: as outras saem dele.

`acerto_casca.json` recua no descanso o avesso da camisa, até 32 mm, para ele não furar a frente na dobra (`comum/casca.py`);
foi calculada com um quadro sim, um não, das oito ações. As prévias com
`_alto` (`attack`, `alert` e `death`) são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
