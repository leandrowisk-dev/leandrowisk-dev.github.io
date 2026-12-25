# Domingos Vasques: animação

Nove ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (60 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–97 | 3,20 | sim | 0 | troca o peso de um pé para o outro e respira fundo; ferramentas baixas |
| `walk-loop` | 1–31 | 1,00 | sim | **0,80 m/s** | pé D apoia no 1, pé E no 16; bamboleio, passo curto |
| `run-loop` | 1–21 | 0,67 | sim | **1,90 m/s** | pé D apoia no 1, pé E no 11 |
| `attack` | 1–40 | 1,30 | não | 0 (pé E avança 34 cm e volta) | a tenaz sobe fechada e **afasta a guarda do outro 4–14**, para a esquerda dele; o martelo sobe atrás do ombro 1–8, tronco girado; investe com o pé esquerdo 7–12; **o martelo desce em diagonal 10–15, de fora para dentro, e acerta no 13 (0,40 s)**; freia e segura 16–19, à frente da barriga; recua o pé 23–30 e volta à guarda; cancelável do 24 |
| `attack_2` | 1–58 | 1,90 | não | 0 (pé E avança 27 cm e volta) | a tenaz entra aberta 4–8 e **morde no 9 (0,27 s)**, o pé E finca; **antecipação 11–21 (0,33 a 0,67 s): braço esquerdo esticado a segurar o outro, martelo armado atrás do ombro direito**; **puxa 21–25** até o quadril e o tronco vira; o martelo cai no mesmo giro e **acerta no 27 (0,87 s)**; segura 28–32; a tenaz larga 32–34; recua o pé 38–46 e volta à guarda; cancelável do 34 |
| `hit` | 1–14 | 0,43 | não | 0 | cruza martelo e tenaz na frente do peito 4–8 e volta |
| `alert` | 1–36 | 1,17 | não | 0 (pé E avança 17 cm e volta) | avistou o inimigo: ombros sobem e o peso vai para trás até o 5 (0,13 s); finca o pé E e **aponta o martelo, com a tenaz aberta à frente do peito: pose forte no 13 (0,40 s)**; segura até o 23; volta à guarda |
| `death` | 1–76 | 2,50 | não, segure o fim | 0 | golpe no 3; solta a tenaz, no chão do 15 ao 19; dois passos para trás 8–17; mão E na ferradura do 17; senta 19–30, assento no chão no 30; martelo toca o chão no 40 e fica solto do ~50; deita 46–59; **a nuca é a última a pousar, no 62**, dá um quique de 1 cm e para no 67; corpo parado do 68 em diante |
| `work-loop` | 1–54 | 1,77 | sim | 0 (pé E avança 28 cm e volta) | a tenaz abre 1–7; passo 7–11; **morde no 12**; puxa e arma o martelo 13–18; **bate no 21 (0,67 s) e no 27 (0,87 s)**; a tenaz solta 28–35; volta 34–54 |

- **Golpe do `attack`:** um só, o do martelo; a tenaz só desvia. Janela de dano nos quadros **12 a 14**. A cabeça do martelo desce de fora para dentro: 1,65 m do chão no 12,
  1,52 m no 13, na altura do rosto de um homem de 1,80 m, e 1,37 m no 14. Alcance: 0,84 m à frente do ponto de partida no 12, 1,02 no 13 e 1,06 no 14, de 20° à direita ao centro.
  Corre a 7 a 11 m/s. Ele não tira os olhos da frente.
- **Golpe do `attack_2`:** quem já segura o outro: um puxão e uma pancada. Para segurar o aviso, pare no **16 (0,50 s)** ou toque o 11–21 mais devagar: a tenaz e o tronco cedem e retomam 2 cm, como
  se o outro puxasse, e a pose aguenta parada. Do 21 ao acerto são 0,20 s. Janela de dano nos quadros **26 e 27**; a cabeça do martelo vem de cima, a 1,55 m do chão no 26 e 1,30 m no 27: ombro ou
  nuca de quem foi puxado para baixo. Alcance: 0,88 m à frente do ponto de partida no 26, 1,03 no 27; corre a 9 a 12 m/s. A boca da tenaz morde a 1,07 m à frente e 1,37 m de altura, e
  no puxão vem até 0,68 m e 1,08 m: se o jogo prender o alvo, é esse o caminho dele do 21 ao 25. Distingue-se do `attack`, em que a tenaz varre fechada e o martelo vem de lado, com investida.
  Distingue-se do `work-loop` (uma pancada, na altura do peito, e não duas na da bigorna).
- **`alert`:** é o aviso de que ele viu o jogador, olhando para a frente do começo ao fim. Do quadro 13 em diante o jogo pode emendar em `run-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **`work-loop`** é o gesto da forja, sem dano: a tenaz morde no 12 e segura até o 27; o martelo bate no 21 e no 27, a 1,15 m de altura e 0,8 m à frente dele.
  Começa e acaba no quadro 1 do `idle-loop`: repete sem salto.
- A tenaz abre no máximo 8° e a mão não escorrega nos cabos.
- Na `death`, corpo de 1,76 × 1,01 m; com as ferramentas caídas ao lado, 1,81 × 1,25 m. Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através do couro (até 5) | Barra da camisa cortada pela calça | Ferramenta no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 1,0 | 0,9 / 0 | 7 / 5 | não | 0,0 |
| `walk-loop` | 0,1 / 0,2 | 0,2 / 0,2 | 0 / 0 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,0 / 0,1 | 0,0 / 1,1 | 0 / 0 | 0 / 0 | não | 0,0 |
| `attack` | 0,1 / 0,2 | 0,2 / 0,6 | 2,5 / 0 | 7 / 6 nas pontas | não | 0,0 |
| `attack_2` | 0,1 / 0,1 | 0,4 / 1,2 | 1,0 / 0 | 7 / 7 nas pontas | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,1 / 1,1 | 0 / 0 | 6 / 5 nas pontas | não | 0,0 |
| `alert` | 0,1 / 0,3 | 0,1 / 1,2 | 1,1 / 0 | 6 / 5 nas pontas | não | 0,0 |
| `death` | ver abaixo | 0,2 / 0,5 até largar | **81** / 27 no 27, sentando (medida bruta, com o que fica escondido) | **100** / 91 no 54, deitando | não | 0,0 no começo |
| `work-loop` | 0,2 / 0,6 | 0,2 / 1,2 | 2,6 / 0 | 7 / 6 nas pontas | não | 0,0 |

`death`, apoios: pés 0,0 enquanto recebem peso; o assento desliza **18 / 19** do 31 ao 46 (limite 10). Chão: a calça entra 8,7 / 2,3, o pior na batida (30), e passa de 3 em 10 quadros na cheia;
a barra da camisa 17,7 / 7,4, o pior no 56, por baixo dele; as ferramentas 0,0 / 0,7. O couro chega ao fim andando 0,2 mm por quadro.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py domingos-vasques [leve]`, mm entre o chão e o ponto mais baixo de cada parte, no `.glb`):

| | cabeça com a touca | costas | bacia | cotovelo E / D | mão D | ombro E / D | joelho E / D | pés |
|---|---|---|---|---|---|---|---|---|
| cheia | **8** (era 174) | 11 | -1 | 8 / 1 | 2 | 103 / 80 | 70 / 70 | 1 / 1 |
| leve | **5** | 7 | 30 | 9 / 7 | 1 | 108 / 78 | 80 / 56 | 1 / 1 |

As costas largas o apoiam: os ombros ficam a 8–10 cm porque o tronco é grosso, e os joelhos a 6–8 cm, com a perna quase esticada entre a nádega e o calcanhar.
A dobra da nuca se divide em 17° na coluna, 6° no pescoço e 23° na cabeça. A mão esquerda está encostada no peitoral, ao lado da ferradura (0,6 mm); era ela que pairava.

Ombros, cotovelos e punhos (`comum/bracos.py`): `idle-loop`, `walk-loop`, `run-loop`, `hit` e `alert` ficam dentro do alcance humano. Fora do limite:
`attack`, punho direito de lado a 48° (limite 45°) no 14; `attack_2`, ombro direito torcido a 87° (limite 80°) do 28 ao 30, com o martelo parado no fim do golpe, e punho a 49° no 28; `death`, punho direito a 55° do 25 ao 33 e do 41 ao 47, com o peso do martelo, e esquerdo a 48° no 10;
`work-loop`, ombro direito torcido até 106° (limite 80°) do 13 ao 17, com o martelo armado, e punho a 56° no 20. O polegar direito fecha em volta do cabo em todas.

### Roupa sobre roupa no peito
O `base` ajusta a cópia de trabalho depois da tabela do avesso (`roupa_junta`, em `animacao.py`), sem mudar triângulos, UV nem textura:
- a camisa coberta pelo peito do avental leva os pesos do couro, e as correias levam os da camisa: a camisa não sai mais pelo couro na leve, salvo na correia esquerda durante o `attack_2` (ver abaixo), e as correias não descolam quando o ombro sobe;
- entre o avental e o ombro, a correia passava até 32 mm acima da camisa e via-se o fundo por baixo dela no `attack`; agora assenta a 9 mm. No alto do ombro subiu 4 mm;
- o verso escuro da correia tem faces maiores que as dela e, na curva do ombro direito, uma saía por cima do couro como um furo preto; agora fica 2,4 mm abaixo da face de fora, conferido no meio de cada face;
- na leve, 13 vértices da camisa recuam até 18 mm por baixo do couro.
O `_mixamo.fbx` não passa por isso e continua como estava.

### As duas faces do couro
O avental é casca dupla: a face de fora (1.260 triângulos) e o avesso, bem mais aberto (288). Na dobra a face de fora faz a curva e o avesso
corta caminho pela corda, até 23 mm, com só 4 a 6 mm de folga: ele saía na frente em manchas recortadas. Os pesos das duas faces já eram iguais.
A correção recua o avesso para dentro, no descanso (845 vértices na cheia e 347 na leve, até 32 mm), sem mexer em UV, textura, pesos nem contagem.
Fica em `acerto_casca.json` e entra no comando `base`. Se a malha do avental mudar, o comando para e pede tabela nova (`comum/casca.py`, `recuar`).

Avesso à vista onde deveria estar a face de fora, na pior de 12 vistas (cm², cheia / leve; `medir` imprime isto em todas as ações):

| `idle-loop` | `walk-loop` | `run-loop` | `attack` | `attack_2` | `hit` | `alert` | `death` | `work-loop` |
|---|---|---|---|---|---|---|---|---|
| 3,9 / 6,9 | 1,0 / 4,9 | 6,9 / 6,4 | 10,8 / 27,4 | 9,3 / 27 | 0 / 6,4 | 14,7 / 12,7 | 115 / 112 | 5,9 / 24 |

Os 115 e 112 da `death` são da cintura, onde o couro dobra sob a barriga enquanto ele deita (57 e 55), vistos de trás da cabeça; duram a queda.
O que sobra na leve é o alto da fenda, à frente dos joelhos.

Fraco ou simplificado:
- `death`, 26–29, só na cheia: a coxa passa pelo couro na dobra do joelho, 81 mm no 27 (67 antes do pouso novo; a olho, de três lados, os quadros são iguais aos de antes). São quatro quadros, no meio da queda.
- `death`, 24–30 e 49–52: a barra da camisa fura a beirada de cima do couro, até 38 (24, cheia) e 52 (30, leve), um ou dois quadros de cada vez.
- `death`, 26–31: visto de frente e de baixo, entre as pernas, a calça não tem fundilho e vê-se a correia das costas; de cima o avental cobre.
- `death`, 30–63: a barra da camisa cruza o lado da calça enquanto ele senta e deita, até 100 mm no 54. Vê-se como barra torta de camisa, e só de lado; a barra tem um osso só.
- `death`: o punho esquerdo afunda no couro do colo do 26 ao 28 e, sentado, a mão fica apertada no peito, e o braço direito raspa a beirada do peitoral do 40 ao 52.
- `idle-loop`: na troca de peso o joelho esquerdo saía pelo couro (até 60 cm² à vista no 49). Os quatro ossos do avental agora andam com ele, no máximo 6,5 mm e 2°; restam lascas de até 3 cm², de 0° a 50° para os dois lados. O primeiro e o último quadro não mudaram, porque as outras ações saem deles.
- `hit`: o braço direito raspa a beirada do couro em um quadro (6 mm).
- `attack`: o alto do braço direito, dentro da manga, entra na alça do couro (até 44 mm, por baixo do pano: não aparece).
- `attack_2`, 8 a 21, só na leve: no ombro esquerdo a camisa aparece através da correia em manchas de 2 a 6 cm². A correia da leve tem poucas faces e corta caminho no ombro torcido;
  dar mais giro ao quadril e menos ao tronco quase não muda nada, por isso a pose ficou como estava.
- `attack_2`: o alto do braço esquerdo entra na alça do couro (até 36 mm, dentro da manga: não aparece), e pela boca da manga arregaçada vê-se o avesso dela na antecipação.
- `work-loop`: o braço direito muda de velocidade de repente na primeira batida (20 e 21); o martelo bate no ar, acima da boca da tenaz.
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
`attack`, `attack_2`, `work-loop`, `hit` e `death`, e nunca ponha mola em `sec_arma`, `sec_tenaz` e `sec_tenaz_b`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_avental_*1` | 3,0 / 0,8 / 0,6 / 0,06 | 0,5 / 0,1 / 0,8 / 0,3 |
| `sec_avental_*2` | 2,2 / 0,7 / 0,8 / 0,06 | 0,4 / 0,1 / 0,6 / 0,2 |
| `sec_camisa_T` | 1,4 / 0,5 / 0,4 / 0,04 | 0,3 / 0,1 / 0,5 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os dois `sec_avental_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,8 e *Damping* 0,6.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,01 mm, no `.glb` e no `.fbx`.

Todo `sec_*` tem giro, posição e escala gravados nas nove ações, mesmo quando não muda: ao trocar de ação, o couro nunca herda a deformação da anterior.
Não filtre esses canais na importação, senão o avental sai do lugar.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `domingos-vasques.001|attack`; marque *Loop Time* nos quatro `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a tenaz não abre, e na `death` as ferramentas não caem.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `attack_2`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Blender**: o importador de FBX liga `sec_avental_E2` e `sec_avental_D2` ao osso-pai (*Connected*) e ignora a posição deles: desligue
  *Connected* nos dois, ou use o `.glb`.
- **Emendas**: `attack`, `attack_2`, `hit`, `alert` e `work-loop` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `domingos-vasques_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, avental, camisa e ferramentas vão presos ao osso-pai:
sem balanço do couro (ao andar e correr, a coxa aparece através do avental, dos dois lados), sem a tenaz abrir, sem ferramentas caindo na morte. As nove ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/domingos-vasques`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/domingos-vasques   DESTINO=personagens/domingos-vasques
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/domingos-vasques/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/domingos-vasques/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c domingos-vasques $v; done; done
# 3. só se a malha mudou: tabela nova do avesso do couro
rm personagens/domingos-vasques/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM casca $TRAB                               # grava acerto_casca.json
# 4. ações, já com a tabela
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
# 5. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/domingos-vasques
python3 estudio/inspecionar_glb.py personagens/domingos-vasques leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5.
  Se foi o `idle-loop`, resolva todas: as outras saem dele;
- só a malha da leve ou só a da cheia: o passo 3 vale igual, porque a tabela é uma para as duas.

Sequência executada inteira em 23/12/2026, ainda com sete ações, numa cópia do repositório, com `TRAB` e `MAT_TRABALHO` novos: os `.glb` e `.fbx` saíram do mesmo tamanho
que os entregues, com as mesmas imagens, os ossos Mixamo idênticos e os do couro a menos de 0,5 mm. Tempo com a máquina dividida:
`modelo.py` 17 min, `materiais.py` cerca de 20, passos 3 e 4 27 min, prévias mais de 20.
As prévias com `_alto` são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
Além da tabela, o `base` ajusta camisa e correias: ver "Roupa sobre roupa no peito".
