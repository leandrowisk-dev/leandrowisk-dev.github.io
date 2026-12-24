# Estêvão Gil: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (58 ossos). Descanso em T-pose; só a túnica usa escala, e só na `death`.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–101 | 3,33 | sim | 0 | respira fundo e troca o peso de lado |
| `walk-loop` | 1–35 | 1,13 | sim | **0,92 m/s** | pé D apoia no 1, pé E no 18 |
| `run-loop` | 1–23 | 0,73 | sim | **2,15 m/s** | pé D apoia no 1, pé E no 12 |
| `attack` | 1–42 | 1,37 | não | 0 (pé E avança 36 cm e volta) | leva o machado para trás do ombro direito 1–8, tronco aberto; segura 8–9; investe com o pé esquerdo e **racha em diagonal 10–15**, do ombro direito dele para baixo e para a esquerda; **acerta no 12–13 (0,38 s)**; freia embaixo e segura 16–20; recua o pé 24–30 e volta à guarda; cancelável do 24 |
| `hit` | 1–16 | 0,50 | não | 0 (pé D recua 13 cm e volta) | encolhe até o 6; pé planta no 5 |
| `alert` | 1–60 | 1,97 | não | 0 | prende o ar 4–10; cabo bate na palma no 22 e no 28; olha para a esquerda 32–44 |
| `death` | 1–70 | 2,30 | não, segure o fim | 0 | machado crava no 9; joelhos no chão ~23; senta de lado ~40; a mão D larga 41–47; ombro no chão ~52; machado deitado no 57, quica e para no 61; o corpo assenta até o 68 |
| `work-loop` | 1–50 | 1,63 | sim | 0 | racha lenha: leva o machado para trás do ombro direito 4–13, tronco aberto; segura 13–15; desce 16–18 com o corpo caindo junto; a lâmina entra na lenha no 18; lâmina presa 19–38; pé na lenha 33–37; solta ~38 |

- **Golpe do `attack`:** um só. Janela de dano nos quadros **12 a 14**. A lâmina vem do alto (1,97 m no 11), entra na altura do ombro do alvo, a 1,64 m do chão
  no 12, e cruza a frente dele no 13, a 1,26 m: do ombro ao peito de um homem de 1,80 m. Alcance do fio: de 0,95 a 1,30 m à frente do ponto de partida, de 15° à
  direita a 14° à esquerda. Corre a 18 m/s. Termina baixa, à frente do joelho esquerdo dele. Ele não tira os olhos da frente.
- **`work-loop`** é o gesto da lenha, sem dano: no 18 a lâmina para a 1,16 m à frente e a 0,34 m do chão, fica presa até o 38 e ele a solta com o pé. Começa e
  acaba no quadro 1 do `idle-loop`: repete sem salto.
- Na `death`, corpo de 1,49 × 0,63 m; com o machado, 1,49 × 0,86 m. Sem sangue.

## Medidas (pior quadro de todos, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna fora da túnica (até 5) | Braço no velo (até 5) | Machado no corpo | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,2 / 1,2 | 0 / 0 | 2,1 / 3,3 | não | 0,0 |
| `walk-loop` | 0,1 / 0,1 | 0,2 / 1,2 | 0 / 0 | 4,3 / 5,0 | não | 0,0 |
| `run-loop` | 0,1 / 0,1 | 0,2 / 1,0 | 0,5 / 0 | 0 / 0 | não | 0,0 |
| `attack` | 0,1 / 0,2 | 0,7 / 2,9 | 0 / 0 | 3,1 / 3,5 no 15 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,3 / 1,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,2 / 1,2 | 0 / 0 | 0 / 0 | encosta no 19 (só na cheia) | 0,0 |
| `death` | ver abaixo | 1,4 / 2,1 | ver abaixo | 0 / 0 | não | 0,0 no começo |
| `work-loop` | 0,1 / 0,2 | 0,5 / 2,9 | 3,8 / 0 | 2,0 / 0,5 | não | 0,1 |

`death`, apoios: o que recebe peso escorrega, enquanto recebe, no máximo 0,0 (pés, 1–17), 1,0 (joelhos, 25–31) e 10,0 (quadril, 40–43).
Chão: o corpo e o machado não entram; o pano entra 3,7 / 7,2 no 52 (limite 10). A mão que larga o cabo de propósito não conta em "Mão ao cabo".

Fora do limite ou fraco:
- `death` 41–45: ao sentar, a coxa direita ainda aparece pela frente da túnica até 23 mm na cheia (44) e 6 na leve (45), dentro dos 25 de
  trânsito. O pano sobe e fica embolado no colo: a túnica só tem quatro ossos para duas coxas que se abrem. Em repouso, nada aparece.
- `death` 37–44: a frente da túnica mostra o avesso por 0,27 s. Os `.glb` saem com material de duas faces, que evita o furo; no `.fbx`, ligar duas faces na engine.
- `death` 36–48: a cunha do cinto entra até 8,5 / 8,7 mm no velo.
- `run-loop` quase não tem fase de voo: lê como trote pesado, de quem não sabe correr.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_tunica_F`, `sec_tunica_T` | `mixamorig:Hips` | frente e costas da túnica: pêndulo com atraso; abrem quando a coxa pede |
| `sec_tunica_E`, `sec_tunica_D` | `mixamorig:Hips` | lados: seguem a coxa do mesmo lado |
| `sec_cunha` | `mixamorig:Hips` | cunha no cinto: balanço curto e rápido |
| `sec_arma` | `mixamorig:RightHand` | machado: a mão corre pelo cabo; gira e anda sozinho enquanto está preso (`work-loop`) e quando cai |

Na `death`, os quatro `sec_tunica_*` são simulados (`comum/saia.py`): giram, se deslocam até 320 mm e usam escala de 0,22 a 2,01, e o pano
cai sobre as coxas e assenta. O velo não tem osso próprio: o atraso dele vem só do tronco.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue em
`attack`, `work-loop`, `hit` e `death` (a queda do pano já vem simulada), e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_tunica_*` | 1,4 / 0,5 / 0,4 / 0,03 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_cunha` | 1,0 / 0,4 / 0,6 / 0,02 | 0,2 / 0,1 / 0,4 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_tunica_*` como raízes, coxas como *Capsule Collider*, *Gravity* 0,4 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,05 mm, no `.glb` e no `.fbx`,
fora os vértices da gola, que `comum/gola.py` acerta na exportação para fechar frestas.

Na `death`, os `sec_tunica_*` trazem chaves de **escala e de posição**. Não filtre esses canais na importação, senão a túnica sai do lugar.
Todo `sec_*` tem giro, posição e escala gravados nas oito ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação da anterior.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `estevao-gil.001|attack`; marque *Loop Time* nos quatro `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*, e o machado deixa de correr na mão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `estevao-gil_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, túnica, cunha e machado vão presos ao osso-pai:
sem balanço de pano, sem mão correndo pelo cabo e sem machado solto na queda. As oito ações daqui não passam pelo Mixamo.

## Regerar
`python3 personagens/estevao-gil/animacao.py base|resolver|medir|exportar|gifs|imagens` (uso no topo do arquivo). As prévias estão em
`animacoes/` (as com `_alto` são vistas a 52°) e as poses-chave das duas versões em `rig_teste.png`.
