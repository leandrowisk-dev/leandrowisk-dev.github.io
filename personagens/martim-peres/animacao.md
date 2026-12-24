# Martim Peres: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (59 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–113 | 3,73 | sim | 0 | vara no vento: verga para o lado e para a frente; olha para trás, para a porta, 54–72 |
| `walk-loop` | 1–37 | 1,20 | sim | **0,98 m/s** | pé D apoia no 1, pé E no 19; joelho sempre dobrado, forcado apontado para a frente |
| `run-loop` | 1–25 | 0,80 | sim | **2,35 m/s** | pé D apoia no 1, pé E no 13 |
| `attack` | 1–44 | 1,43 | não | 0 (pé E avança 46 cm e volta) | recolhe o forcado 1–8; segura no 9; investe 10–12; **acerta no 13 (0,40 s)**; arranca 16–20; guarda 21–28; volta 29–44; cancelável do 21 |
| `hit` | 1–16 | 0,50 | não | 0 | verga para trás à altura do peito, o cabo sobe para aparar 3–8 |
| `alert` | 1–77 | 2,53 | não | 0 | dentes do forcado no chão no 20 (som); ergue a aba do chapéu com o dedo 31–46 e olha longe; meio passo de lado 51–60, tapando a porta; volta |
| `death` | 1–80 | 2,63 | não, segure o fim | 0 | crava os dentes no 8 e se apoia no cabo; joelho D no 17, joelho E no 22; o chapéu sai no 23, bate no 39 e para no 54; larga o forcado, que bate no 34; dobra-se sobre as coxas 36–49; tomba para a esquerda 50–61; tudo parado do 71 |
| `work-loop` | 1–54 | 1,77 | sim | 0 | gesto do ofício: espeta baixo no 14, ergue o feno de lado 18–26, vira no 30 |

## `attack`: estocada ao peito
Alvo de pé, de 1,80 m. **Janela de dano: 12 a 15.** As pontas acertam a **1,42 a 1,49 m** de altura; no 13 estão a **1,92 m** à frente da
origem do personagem, 5 cm à esquerda dela. A pontaria é reta para a frente (−Y no Blender, +Z no `.glb`).

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através da túnica (até 5) | Forcado no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,6 / 5,0 em 2 quadros | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,3 / 3,0 | 0,4 / 1,9 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,5 / 2,6 | 0,5 / 2,2 | **21 / 12** | não | 0,0 |
| `attack` | 0,9 / 7,5 | 0,5 / 3,2 | 0,8 / 1,0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,4 / 2,3 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,3 / 1,4 | 0 / 0 | o cabo raspa a manga direita no 20–30 | 0,0 |
| `death` | ver abaixo | 0,7 / 3,0 até largar | ver abaixo | ver abaixo | 0,0 no começo |
| `work-loop` | 1,3 / 7,6 | 0,5 / 3,6 | 0 / 0 | roça a barra da túnica em 7 quadros | 0,0 |

O que sobra:
- `run-loop`: a coxa passa da beirada de cima da dobra da túnica, 21 mm na cheia; à vista são até 7 cm² na pior de doze vistas.
- `attack` e `work-loop`: os 7,5 mm da leve são a ponta do pé girando quando o calcanhar levanta; o pé inteiro não anda.
- `death`, a ação com mais sobras:
  - ao ajoelhar, o joelho direito afunda até 31 mm no chão (15–19) e, já apoiado, escorrega 31 mm; o esquerdo, 10;
  - o cabo atravessa a manga e o lado direito do peito do 15 ao 25, o pior no 17, enquanto ele se apoia; antes, do 4 ao 7, roça a dobra da túnica;
  - dobrado sobre as coxas, a perna entra até 42 mm na túnica; no tombo, a coxa esquerda afunda 48 mm no chão (52) e a barra 31 (57); no fim, 10 mm de
    barra ficam sob o chão, por baixo dele.
- O avesso da túnica aparece em manchas de até 21 cm² na corrida e 23 na `death`: é a prega da frente, vista de baixo.
- O punho esquerdo chega a 90° de torção na guarda do `attack`, e o direito a 74° de dobra na `death`.
- Não há osso de olho: o olhar é a cabeça.

## O que mudou em relação ao design
- `attack` deixou de ser o gesto do feno, que passou inteiro para `work-loop`.
- `death`: ajoelha primeiro a perna direita, a de trás. O chapéu cai por gravidade, e por isso não segue os quadros do design.
- O forcado parado fica 25 a 35 mm mais perto do corpo, para o cotovelo esquerdo não travar.
- A frente alta da calça, sempre coberta, entra até 40 mm (`calca_sob_a_tunica`, em `animacao.py`): com a coxa dobrada ela subia por cima da
  dobra do pano. Só posição de vértice: triângulos, UV e pesos não mudam. No `.glb` as normais
  novas partem mais 1 vértice na cheia (16 561) e 2 na leve (5 441).

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_tunica_FE`, `sec_tunica_FD` | `mixamorig:Hips` | frente da barra: abre com a coxa, cai no colo na `death` |
| `sec_tunica_TE`, `sec_tunica_TD` | `mixamorig:Hips` | costas da barra: balança com atraso |
| `sec_fita` | `mixamorig:LeftForeArm` | pontas da fita do pulso: pêndulo |
| `sec_chapeu` | `mixamorig:Head` | na cabeça, com um pouco de atraso; solto na `death` |
| `sec_arma` | `mixamorig:RightHand` | forcado: as duas mãos correm no cabo; solto na `death` |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida para lã, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma` nem em `sec_chapeu`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_tunica_*` | 2,4 / 0,6 / 0,6 / 0,05 | 0,4 / 0,1 / 0,6 / 0,3 |
| `sec_fita` | 0,6 / 0,3 / 1,0 / 0,01 | 0,2 / 0,05 / 0,1 / 0,2 |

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
`_alto` são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
