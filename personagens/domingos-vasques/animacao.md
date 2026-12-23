# Domingos Vasques: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (60 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–97 | 3,20 | sim | 0 | troca o peso de um pé para o outro e respira fundo; ferramentas baixas |
| `walk-loop` | 1–31 | 1,00 | sim | **0,80 m/s** | pé D apoia no 1, pé E no 16; bamboleio, passo curto |
| `run-loop` | 1–21 | 0,67 | sim | **1,90 m/s** | pé D apoia no 1, pé E no 11 |
| `attack` | 1–54 | 1,77 | não | 0 (pé E avança 28 cm e volta) | a tenaz abre 1–7; passo 7–11; **morde no 12**; puxa e arma o martelo 13–18; **bate no 21 (0,67 s) e no 27 (0,87 s)**; a tenaz solta 28–35; volta 34–54; cancelável do 42 |
| `hit` | 1–14 | 0,43 | não | 0 | cruza martelo e tenaz na frente do peito 4–8 e volta |
| `alert` | 1–64 | 2,10 | não | 0 | estica 1–18; bate o martelo na tenaz no 24 (som); olha para a esquerda 33–46; volta |
| `death` | 1–76 | 2,50 | não, segure o fim | 0 | golpe no 3; solta a tenaz, no chão do 15 ao 19; dois passos para trás 8–17; mão E na ferradura do 17; senta 19–30, assento no chão no 30; martelo toca o chão no 40 e fica solto do ~50; deita 46–62; o couro para no ~70 |

- `attack` é um só: o alvo fica preso do 12 ao 27. Dano em 20–21 e em 26–27. A cabeça do martelo desce de 1,66 m, atrás do ombro, a 1,0 m de altura e 0,8 m à frente dele.
  Ela nunca passa a menos de 388 mm da mão esquerda.
- A tenaz abre no máximo 8° e a mão não escorrega nos cabos.
- Na `death`, corpo de 1,76 × 1,01 m; com as ferramentas caídas ao lado, 1,81 × 1,25 m. Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através do couro (até 5) | Barra da camisa cortada pela calça | Ferramenta no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 1,0 | **8,3** / 3,1 | 7 / 5 | não | 0,0 |
| `walk-loop` | 0,1 / 0,2 | 0,2 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,0 / 0,1 | 0,0 / 1,1 | 0 / 0 | 0 / 0 | não | 0,0 |
| `attack` | 0,2 / 0,6 | 0,3 / 1,2 | 3,0 / 3,3 | 7 / 6 nas pontas | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,1 / 1,1 | 0 / 0 | 6 / 5 nas pontas | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,2 / 0,5 | 0 / 0 | 6 / 5 nas pontas | só o toque do 24 | 0,0 |
| `death` | ver abaixo | 0,2 / 0,5 até largar | à vista: **40** / 0 em trânsito (até 25), 0 em repouso | à vista: **95** / 80 em trânsito, 9 / 0 em repouso | não | 0,0 no começo |

`death`, apoios: pés 0,0 enquanto recebem peso; o assento desliza **21 / 22** do 31 ao 46 (limite 10). Chão: a calça entra 8,7 num quadro só, o da batida (30);
a barra da camisa 9,9 no 57 e 9,0 no fim, por baixo dele; as ferramentas 0,0 / 0,7. O couro chega ao fim andando 0,2 mm por quadro.

### As duas faces do couro
O avental é casca dupla: a face de fora (1.260 triângulos) e o avesso, bem mais aberto (288). Na dobra a face de fora faz a curva e o avesso
corta caminho pela corda, até 23 mm, com só 4 a 6 mm de folga: ele saía na frente em manchas recortadas. Os pesos das duas faces já eram iguais.
A correção recua o avesso para dentro, no descanso (845 vértices na cheia e 347 na leve, até 32 mm), sem mexer em UV, textura, pesos nem contagem.
Fica em `acerto_casca.json` e entra no comando `base`. Se a malha do avental mudar, o comando para e pede tabela nova (`comum/casca.py`, `recuar`).

Avesso à vista onde deveria estar a face de fora, na pior de 12 vistas (cm², cheia / leve; `medir` imprime isto em todas as ações):

| | `idle-loop` | `walk-loop` | `run-loop` | `attack` | `hit` | `alert` | `death` |
|---|---|---|---|---|---|---|---|
| antes | 0 / 6,9 | 11,8 / 5,9 | 16,7 / 18,1 | 17,2 / 23,5 | 9,3 / 6,9 | 1,0 / 3,4 | 117 / 75 |
| agora | 0 / 6,9 | 1,0 / 4,9 | 6,9 / 6,4 | 6,9 / 19,1 | 0 / 6,4 | 1,0 / 2,9 | 43 / 35 |

Da camisa, na leve, eram até 25 cm² e agora são 0. Os 43 e 35 da `death` são da cintura, onde o couro dobra sob a barriga (57 e 53), vistos de trás da cabeça; na cheia o avesso passa 1,4 mm à frente.
O que sobra na leve é o alto da fenda, à frente dos joelhos.

Fraco ou simplificado:
- `death`, 26–29, só na cheia: a coxa aparece através do couro na dobra do joelho, 40 mm no 28. São quatro quadros, no meio da queda.
- `death`, 24–30 e 49–52: a barra da camisa fura a beirada de cima do couro, até 38 (24, cheia) e 52 (30, leve), um ou dois quadros de cada vez.
- `death`, 30–63: a barra da camisa cruza o lado da calça enquanto ele senta e deita, até 95 mm no 56 e 57. Vê-se como barra torta de camisa, e só de lado; a barra tem um osso só.
- `death`: o punho esquerdo afunda no couro do colo do 26 ao 28 e encosta nele até o 54, e o braço direito raspa a beirada do peitoral do 40 ao 52.
- `idle-loop`: os 8 mm de coxa no couro, no 49, e os 7 da camisa vêm da pose parada do modelo.
- `hit`: o braço direito raspa a beirada do couro em um quadro (6 mm).
- `attack`: o punho direito chega ao limite nas batidas (torção 72°, dobra 64°, do 20 ao 22).
- O martelo bate no ar, acima da boca da tenaz: quem recebe o golpe é o alvo preso.
- O couro dobra só por quatro ossos: cai como placa pesada, sem vincos miúdos. Não há osso de olho: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_avental_E1`, `sec_avental_D1` | `mixamorig:Hips` | metade de cima de cada aba: balança pouco, com atraso, e volta devagar |
| `sec_avental_E2`, `sec_avental_D2` | o `1` do mesmo lado | do joelho à barra: atrasa mais; escala de 0,97 a 1,03 |
| `sec_camisa_T` | `mixamorig:Hips` | barra de trás da camisa; escala de 0,85 a 1,23 |
| `sec_arma` | `mixamorig:RightHand` | martelo: parado na mão, solto na `death` |
| `sec_tenaz` | `mixamorig:LeftHand` | tenaz: parada na mão, solta na `death` |
| `sec_tenaz_b` | `sec_tenaz` | a segunda metade: abre e fecha pelo rebite |

O couro é simulado em todas as ações, menos no `idle-loop` (pêndulo), com peso, contato com as pernas e chão. Os ossos também se deslocam: até 72 mm em pé e 339 na `death`.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida para couro pesado, não testados numa engine. Desligue em
`attack`, `hit` e `death`, e nunca ponha mola em `sec_arma`, `sec_tenaz` e `sec_tenaz_b`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_avental_*1` | 3,0 / 0,8 / 0,6 / 0,06 | 0,5 / 0,1 / 0,8 / 0,3 |
| `sec_avental_*2` | 2,2 / 0,7 / 0,8 / 0,06 | 0,4 / 0,1 / 0,6 / 0,2 |
| `sec_camisa_T` | 1,4 / 0,5 / 0,4 / 0,04 | 0,3 / 0,1 / 0,5 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os dois `sec_avental_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,6.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,01 mm, no `.glb` e no `.fbx`.

Todo `sec_*` tem giro, posição e escala gravados nas sete ações, mesmo quando não muda: ao trocar de ação, o couro nunca herda a deformação da anterior.
Não filtre esses canais na importação, senão o avental sai do lugar.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `domingos-vasques.001|attack`; marque *Loop Time* nos três `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a tenaz não abre, e na `death` as ferramentas não caem.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Blender**: o importador de FBX liga `sec_avental_E2` e `sec_avental_D2` ao osso-pai (*Connected*) e ignora a posição deles: desligue
  *Connected* nos dois, ou use o `.glb`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `domingos-vasques_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, avental, camisa e ferramentas vão presos ao osso-pai:
sem balanço do couro, sem a tenaz abrir, sem ferramentas caindo na morte. As sete ações daqui não passam pelo Mixamo.

## Regerar
`python3 personagens/domingos-vasques/animacao.py base|resolver|medir|exportar|gifs|imagens` (uso no topo do arquivo). As prévias estão em
`animacoes/` (as com `_alto` são vistas a 52°) e as poses-chave das duas versões em `rig_teste.png`.
