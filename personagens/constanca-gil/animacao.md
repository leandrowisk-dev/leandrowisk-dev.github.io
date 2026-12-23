# Constança Gil: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (62 ossos). Descanso em T-pose, nenhum osso em escala.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–101 | 3,33 | sim | 0 | balança 8 mm em quatro tempos; a esquerda abre e fecha; a cabeça vai de um lado ao outro |
| `walk-loop` | 1–31 | 1,00 | sim | **0,90 m/s** | pé D apoia no 1, pé E no 16 |
| `run-loop` | 1–21 | 0,67 | sim | **2,45 m/s** | pé D apoia no 1, pé E no 11; a esquerda na altura da saia |
| `attack` | 1–36 | 1,17 | não | 0 (pé E avança 15 cm e volta) | esquerda avança 1–6; **agarra 7–9**; foice entra 10–12; puxa 13–15; **acerto no 14 = 0,43 s**; repara 16–23; solta 24; cancelável do 28 |
| `hit` | 1–15 | 0,47 | não | 0 (pé D recua 8,5 cm e volta) | mão no rosto no 4; corpo todo girado no 6; a saia chega ~3 quadros depois |
| `alert` | 1–75 | 2,47 | não | 0 | cabeça inclina e palma sobe 14–20; cabo bate na coxa no 27, 34, 41 e 48; espera 49–58; volta |
| `death` | 1–65 | 2,13 | não, segure o fim | 0 | larga a foice 3–5, ela bate no chão no 17 e para no 20; joelho D ~17, joelho E ~22; mão E no chão no 31; senta 32–37; deita 44–50; assenta até o 63 |

- No `attack`, a esquerda agarra a 0,69 m à frente dela, 0,90 m do chão, e puxa até 0,55 m. Dano só no 14. No acerto a lâmina passa a 191 mm da mão esquerda (mínimo pedido: 60).
- Na `death`, corpo de 1,41 × 0,68 m; com a foice caída ao lado, 1,43 × 0,80 m. O chapéu fica atado. Sem sangue.

## Medidas (pior quadro de todos, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna fora da saia (até 5) | Mão ou punho no vestido e na saia presa (até 5) | Foice no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,1 / 0,2 | 0,1 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,1 / 0,2 | 0,1 / 0,3 | 0 / 0 | 0 / 0,1 | não | 0,0 |
| `attack` | 0,1 / 0,3 | 0,2 / 0,4 | 0 / 0 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,2 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,1 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `death` | não se aplica | 0,1 / 0,3 até largar | não se aplica | 0 / 0 | não | 0,0 no começo |

Chão, na `death`: o corpo não entra, a foice 0,9 / 0,6 num quadro, o pano 5,4 / 6,8 (limite 10).

Fraco ou simplificado:
- `run-loop`: a esquerda acompanha a saia de punho fechado, perto do pano, mas não o prende: o pano não franze na mão.
- `alert`: o cabo para a poucos milímetros da saia, sem afundar o pano.
- `death` 15–65: no chão, a saia veste as pernas por ossos, não por simulação. De frente e do alto cobre bem; por trás, do 17 ao 45, calcanhares
  e canelas atravessam o pano (até 90 mm na cheia, 34 na leve). Na leve, a saia de baixo cruza a saia presa até 28 mm. O remendo das
  costas afunda em parte na saia presa quando ela se estica.
- `death`: joelhos e pés escorregam no chão enquanto ela cai.
- Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_F1`, `_T1`, `_E1`, `_D1` | `mixamorig:Hips` | metade de cima da saia (frente, trás, esquerda, direita): pêndulo com atraso; abre quando a perna pede |
| `sec_saia_F2`, `_T2`, `_E2`, `_D2` | o `1` do mesmo lado | do joelho à barra: atrasa mais que o de cima |
| `sec_lenco` | `mixamorig:Neck` | ponta do lenço nas costas |
| `sec_arma` | `mixamorig:RightHand` | foice: parada na mão, solta na `death` |

Na `death`, os `sec_saia_*` também se deslocam (até 162 mm), para a saia acompanhar coxas e canelas.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue em
`attack`, `hit` e `death`, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*1` | 1,6 / 0,5 / 0,4 / 0,05 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_saia_*2` | 1,0 / 0,4 / 0,6 / 0,06 | 0,2 / 0,1 / 0,3 / 0,2 |
| `sec_lenco` | 0,9 / 0,4 / 0,6 / 0,02 | 0,2 / 0,1 / 0,4 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_saia_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,5 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,02 mm, no `.glb` e no `.fbx`.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `constanca-gil.001|attack`; marque *Loop Time* nos três `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*, e a `death` perde a foice caindo e a saia no chão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Blender**: o importador de FBX liga `sec_saia_E2` ao osso-pai (*Connected*) e ignora o deslocamento dele: a saia sai até 53 mm do lugar
  na `death`, só ali.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `constanca-gil_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia, lenço e foice vão presos ao osso-pai:
sem balanço de pano, sem foice caindo na morte. As sete ações daqui não passam pelo Mixamo.

## Regerar
`python3 personagens/constanca-gil/animacao.py base|resolver|medir|exportar|gifs|imagens` (uso no topo do arquivo). As prévias estão em
`animacoes/` (as com `_alto` são vistas a 52°) e as poses-chave das duas versões em `rig_teste.png`.
