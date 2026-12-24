# Estêvão Gil: animação

Oito ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (58 ossos). Descanso em T-pose; só a túnica usa escala, e só na `death`.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–101 | 3,33 | sim | 0 | respira fundo e troca o peso de lado |
| `walk-loop` | 1–35 | 1,13 | sim | **0,92 m/s** | pé D apoia no 1, pé E no 18 |
| `run-loop` | 1–23 | 0,73 | sim | **2,15 m/s** | pé D apoia no 1, pé E no 12 |
| `attack` | 1–42 | 1,37 | não | 0 (pé E avança 22 cm e volta) | leva o machado para o alto, atrás do ombro direito, 1–7; segura 7–9; investe com o pé esquerdo e **desce reto 10–15**; **acerta no 12–13 (0,37 a 0,40 s)**; freia na altura da cintura e segura 16–20; recua o pé e volta à guarda 24–37; cancelável do 24 |
| `hit` | 1–16 | 0,50 | não | 0 (pé D recua 13 cm e volta) | encolhe até o 6; pé planta no 5 |
| `alert` | 1–37 | 1,20 | não | 0 (os pés abrem e voltam) | susto até o 5 (0,13 s): cabeça e ombros sobem, o peso vai para trás; os pés abrem 5–13; **pose forte no 13–14 (0,42 s)**: machado atravessado no peito, queixo para a frente; segura até o 24; volta à guarda |
| `death` | 1–64 | 2,10 | não, segure o fim | 0 | crava o machado no 9 (som) e se apoia nele; joelhos no chão no 25 (som); a mão D larga ~37 e a E ~42; tomba de bruços 40–50; o machado cai para a esquerda dele, pousa no 52 (som), quica e para no 56; cabeça e braços no chão no 55; pano parado no 58 |
| `work-loop` | 1–50 | 1,63 | sim | 0 | racha lenha: sobe 4–13; segura 13–15; desce 16–18; a lâmina entra na lenha no 18 e fica presa 19–38; pé na lenha 33–37; solta ~38 |

- **Golpe do `attack`:** um só, de cima para baixo. Janela de dano nos quadros **12 e 13**. O fio passa a 1,47 m do chão no 12, 1,25 m à frente do ponto de partida, e a 1,13 m no 13, a
  1,35 m à frente: do peito à barriga de um homem de 1,80 m. Vem do alto (2,00 m no 11) a 22 m/s e para a 0,64 m do chão. Bate alvo entre 0,9 e 1,4 m. Ele não tira os olhos da frente.
  Não prende nem solta a lâmina com o pé (isso ficou só no `work-loop`): no erro do golpe não é preciso saltar quadro nenhum.
- **`alert`:** é o aviso de que ele viu o jogador, olhando para a frente do começo ao fim. Do quadro 13 em diante o jogo pode emendar em `run-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **`work-loop`** é o gesto da lenha, sem dano: no 18 a lâmina para a 1,16 m à frente e a 0,34 m do chão, fica presa até o 38 e ele a solta com o pé. Começa e
  acaba no quadro 1 do `idle-loop`: repete sem salto.
- Na `death`, ele termina de bruços, com o rosto virado para a esquerda dele, e ocupa 1,47 × 1,65 m; com o machado, 1,83 × 1,65 m. Sem sangue.

## Medidas (pior quadro de todos, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna fora da túnica (até 5) | Braço no velo (até 5) | Machado no corpo | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,3 / 1,1 | 0 / 0 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,1 / 0,1 | 0,4 / 1,4 | 0 / 0 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,1 / 0,1 | 0,2 / 0,9 | 0,5 / 0 | 0 / 0 | não | 0,0 |
| `attack` | 0,1 / 0,2 | 0,7 / 1,9 | 0 / 0 | 3,7 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,2 / 0,7 | 0 / 0 | 0 / 0 | não | 0,0 |
| `alert` | 0,1 / 0,1 | 0,7 / 1,3 | 0 / 0 | 4,6 / 0 | não | 0,0 |
| `death` | 0,0 (1–17) | 0,6 / 1,9 | **9,7 / 8,1** no 22 | **10,5 / 7,0** no 42, 6 quadros | não | 0,0 no começo |
| `work-loop` | 0,1 / 0,2 | 0,7 / 1,7 | 3,8 / 0 | **35 / 26** no 15 e no 38 | não | 0,1 |

A mão que larga o cabo de propósito não conta em "Mão ao cabo". Na `death` o corpo entra no chão até 6,6 / 9,0 (51–55, no baque), o pano até 10,3 / 9,8.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py estevao-gil [leve]`, mm entre o chão e o ponto mais baixo de cada parte, no `.glb`):

| | cabeça | bacia | cotovelo E / D | mão E / D | joelho E / D | pé E / D |
|---|---|---|---|---|---|---|
| cheia | **1** (era ~190) | 16 | 2 / 3 | 1 / 1 | 14 / 5 | 1 / 1 |
| leve | **7** | 10 | 2 / 2 | −1 / 4 | 19 / 9 | 4 / 4 |

Os ombros ficam a 7–10 cm: quem encosta é o peito. A túnica cai sobre as coxas e os lados descem até perto do chão. Entre as pernas, o painel de trás passa de uma coxa à outra, em cima delas: é curto e só tem
um osso no meio, não afunda até o chão.

O que pende é só a cunha do cinto (`sec_cunha`), medida em todos os quadros: nunca passa do horizonte (o mais alto é −13° no `work-loop`; −52° no `walk-loop` e −72° no `idle-loop`), não encosta no machado e, na `death`, não anda mais
de 1 mm por quadro do 56 em diante. Na `death` 8–40, no `run-loop` e no `work-loop`, ela gira até 27° para passar por cima da túnica que a coxa levanta (`cunha_por_fora`); antes sumia dentro do pano.
Encosta na lã e na coxa: a quina de dentro ainda entra nelas, sem aparecer.

Ombros, cotovelos e punhos (`comum/bracos.py`): `idle-loop`, `walk-loop`, `run-loop` e `alert` ficam dentro do alcance humano. No golpe as mãos abraçam o cabo pelos lados, com o polegar por cima e nenhuma palma virada para cima; os polegares fecham em volta do cabo em todas as ações. Fora do limite:
- `attack`: punhos de lado a 50° e 48° no 12 e 14–15 (limite 45°), no tranco do golpe; antebraço direito a 93° no 5–6 (limite 85°), ao subir. Nenhuma mão salta mais de 30° de um quadro para o outro.
- `hit`: ombro esquerdo a 94° no 3–4 (limite 90°).
- `death`: troca de pega no 6–9, com a mão aberta (salto de 37° no 7); punho direito de lado até 49° no 8–20 (limite 32°); ombro direito a 118° no braço caído do fim.
- `work-loop`: na descida, 16–17, os punhos giram 52° num quadro (eram 78°), e a mão direita mostra a palma por três quadros ao soltar a lâmina, 39–41.

### Acertos na cópia de trabalho
O `base` ajusta pesos e alguns vértices escondidos (`ombro_junto`, em `animacao.py`), sem mudar triângulos, UV nem textura:
- ombros: túnica e manga têm os mesmos pesos na boca da manga, que saía por baixo do velo em dentes escuros com o braço à frente; na cheia, o toco da túnica fica por dentro da manga;
- a tampa escura de dentro da túnica segue a túnica;
- só na leve: a beirada de cima da túnica segue o velo (fechou a fresta escura abaixo do cinto), as faces escondidas do peito recuam 14 mm (furavam o velo no `run-loop`) e o joelho não fura mais o remendo.

Fraco, mas não errado: o `run-loop` quase não tem fase de voo e lê como trote pesado, de quem não sabe correr.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_tunica_F`, `sec_tunica_T` | `mixamorig:Hips` | frente e costas da túnica: pêndulo com atraso; abrem quando a coxa pede |
| `sec_tunica_E`, `sec_tunica_D` | `mixamorig:Hips` | lados: seguem a coxa do mesmo lado |
| `sec_cunha` | `mixamorig:Hips` | cunha no cinto: balanço curto e rápido |
| `sec_arma` | `mixamorig:RightHand` | machado: a mão corre pelo cabo; gira e anda sozinho enquanto está preso (`work-loop`) e quando cai |

Na `death`, os quatro `sec_tunica_*` são simulados (`comum/saia.py`): giram, se deslocam até 58 mm e usam escala de 0,97 a 1,42, e o pano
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
