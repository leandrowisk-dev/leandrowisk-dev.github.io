# Guiomar Nunes: animação

Nove ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–109 | 3,60 | sim | 0 | ela é a porta: respira fundo e a tampa sobe com o peito; a cabeça vai para a direita e escuta 57–75; o cutelo gira no punho 60–81 |
| `walk-loop` | 1–27 | 0,87 | sim | **0,70 m/s** | pé D apoia no 1, pé E no 14; passo curto, rente ao chão |
| `run-loop` | 1–17 | 0,53 | sim | **1,90 m/s** | pé D apoia no 1, pé E no 9; tampa colada ao peito, véu no ar |
| `attack` | 1–44 | 1,43 | não | 0 (pé E avança 28 cm e volta) | arma o cutelo ao alto 1–6; **empurra com a tampa no 9 e no 10**; abre-a para a esquerda e desce o cutelo por cima 11–13; **acerta no 14 (0,43 s)**; puxa a lâmina 15–17; segura até o 20; volta 21–44; cancelável do 21 |
| `hit` | 1–19 | 0,60 | não | 0 | a tampa sobe até a boca em três quadros; o tranco vem no 5 e dobra-lhe os joelhos |
| `alert` | 1–37 | 1,20 | não | 0 | avistou-o: ombros e tampa sobem no susto 4–5; **pose forte no 13**: cutelo apontado, de braço esticado, a tampa fechada diante do corpo; segura até o 22; volta 23–37 |
| `death` | 1–80 | 2,63 | não, segure o fim | 0 | joelho D no 17, joelho E no 20; a ponta do cutelo toca o chão no 22 e ele deita no 27; a tampa pousa de pé no 24 (som); as duas mãos na borda 31–45; o pé da tampa escorrega e ela cai de chapa no 50 (som); a madeira escorrega para a frente e para a esquerda dela, 50–63, e Guiomar estende-se de bruços no chão, rosto de lado, a mão E em cima da tampa e a D no chão; tudo parado do 72 |
| `yield` | 1–86 | 2,83 | não | 0 | rende-se: estende o cutelo para o lado direito e abre os dedos no 13; **o cutelo bate no 26 (0,83 s, som)** e para no 33; a direita vai à borda da tampa 29, baixa-a e larga-a a um palmo do chão no 41; **o pé da tampa bate no 46 (1,50 s, som)** e ela tomba para a frente, **de chapa no 56 (1,83 s, som)**; a esquerda corre para as chaves 30–56; endireita-se com a direita aberta até o 70 |
| `yield-loop` | 1–181 | 6,00 | sim | 0 | rendida, direita, a mão direita aberta ao lado; a esquerda não sai de cima das chaves e aperta-as mais do 70 ao 146, com o queixo a subir; cutelo e tampa ficam no chão |

## `attack`: a porta bate e a tranca cai
Alvo de pé, de 1,80 m, a cerca de 1 m. Dois acertos:
- **empurrão da tampa, 9 a 10**: a face de fora chega a **0,89 m** à frente da origem do personagem, com o centro a 1,15 m de altura. Desequilibra; dano pequeno.
- **corte do cutelo, 13 a 15**: no 14 a lâmina está entre **1,33 e 1,43 m** de altura e a ponta a **1,19 m** à frente (13: 1,56 a 1,66 m; 15: 1,17 a 1,27 m).
  É curto: aproxime-a a 1 m do alvo antes de tocar a ação.

## `yield` e `yield-loop`: a rendição
As ferramentas são o cutelo (`sec_arma`) e a tampa (`sec_tampa`). **Sons: cutelo aos 0,83 s; pé da tampa aos 1,50 s; tampa de chapa aos 1,83 s, o mais forte.** As chaves (`sec_chaves`) não caem: ficam debaixo da mão.

- **Entrar**: o `yield` parte de qualquer ponto do `idle-loop` (mistura de 0,15 a 0,20 s) e do fim do `hit` (sem mistura: é a mesma pose). De `walk-loop`, `run-loop` ou `attack`, passe
  primeiro pelo `idle-loop`. Toque-o uma vez só (`LoopOnce`, `clampWhenFinished`).
- **Ficar**: o último quadro do `yield` é o primeiro do `yield-loop`, em todos os ossos. Emende **sem mistura**. O laço tem 6,0 s, fecha sem salto e pode repetir quanto for preciso.
- **No chão**: o cutelo à direita dela, a 44 cm do pé; a tampa à frente, com a face de fora para baixo, a 40 cm do pé. Tudo parado no laço. Para o jogador chegar perto, tire a colisão à tampa.
- **Voltar ao `idle-loop`, se o jogo precisar**: não misture. A mistura traria o cutelo e a tampa do chão a voar para as mãos.
  Há três saídas: (1) tocar o `yield` ao contrário, de preferência com a câmera noutro lado; (2) cortar para o `idle-loop` num quadro em que ela não se veja; (3) esconder a ferramenta (escala 0 em `sec_arma` e `sec_tampa`,
  por cima da animação) e deixar no chão uma cópia solta, `props/`, na posição que o osso tem no laço; depois misturar 0,25 s, já de mãos vazias.
- **Se ela morrer rendida**: a `death` começa com a ferramenta na mão, e o mesmo aviso vale.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo e à pega (até 3) | Perna através da saia (até 5) | Cutelo e tampa no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 0,5 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,0 / 0,0 | 0,1 / 0,5 | 0 / 0 | não | 0,0 |
| `run-loop` | 1,9 / 1,9 | 0,1 / 0,5 | 0 / 0 | não | 0,0 |
| `attack` | 0,0 / 0,0 | 0,1 / 0,6 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,1 / 0,5 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,1 / 0,7 | 0 / 0 | não | 0,0 |
| `death` | 0,0 até ajoelhar | 0,1 / 0,5 até largar | 0 / 8, no 15 | a mão D raspa a borda da tampa no 53, um quadro (14 / 7) | 0,0 no começo |
| `yield` | 0,2 / 0,2 | 0,1 / 0,6 até largar | 0 / 0 | não, nem na queda | 0,0 no começo e no fim |
| `yield-loop` | 0,0 / 0,0 | mãos livres | 0 / 0 | não | 0,0 (ciclo) |

O que sobra:
- A barra da saia roça o chão: o pano entra até 11 mm e o avesso, que não se vê, até 36. Em piso que desce, isso não abre vão.
- `death`: ao ajoelhar, debaixo da saia, os joelhos escorregam até 32 mm e as canelas entram 40 no chão (23–24); a tampa entra 16 no 24, ao pousar.
  Ao cair, o avesso da saia aparece em até 14 cm² (57). Deitada, a frente da saia entra 26 mm no chão e o passador das chaves 20, debaixo da barriga; as chaves, 11.
- `alert`: a mão roça o vestido 7 mm no 28, ao voltar. O véu assenta nas costas; de pé, a raiz dele entra nelas de 13 a 45 mm conforme a ação, por baixo da queda. Caída (`death`, do 68 em diante), ele fica inteiro por cima do vestido, a cerca de 28 mm das costas (eram 40 a 50).
- `yield`, 47–55: ao passar para as chaves, a mão esquerda carrega na barriga da saia e do vestido até 31 mm (0 no laço); o pano não cede, mas nada fura à vista. Cutelo e tampa não entram no chão.
- Não há osso de olho: o olhar é a cabeça.

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py guiomar-nunes [leve]`: mm entre o chão e o ponto mais baixo de cada parte, no `.glb`; negativo é dentro do chão):

| | cabeça | bacia | ombro E / D | cotovelo E / D | mão E / D | joelho E / D | pé E / D |
|---|---|---|---|---|---|---|---|
| cheia | **4** (estava em cima da tampa) | 4 | 40 / 38 | 16 / 10 | 37 / 6 | 1 / 12 | 2 / 2 |
| leve | **4** | 5 | 44 / 42 | 24 / 15 | 37 / 6 | 1 / 12 | 1 / 1 |

A mão E está sobre a tampa, que tem 3 cm e meio de altura. As costas ficam a 96: ela está de bruços.

## Braços dentro do alcance humano
Mão presa ao cabo e nada atravessado não provam que a pose é possível. `python3 $ANIM bracos $TRAB` mede cada quadro no referencial do peito
(`comum/bracos.py`): braço cruzado até 45° além da frente; cotovelo até 75° acima do ombro e sempre abaixo dele com a mão baixa; giro do úmero de −80° a
90°; antebraço até 85°; punho de −75° a 80° na dobra e de −45° a 32° de lado; mão até 60° torcida sobre o antebraço; cotovelo fechado até 145°. Conta
também a junta que salta: mais de 30° de mudança de passo num quadro, ou mão que gira mais de 30° sobre o antebraço de um quadro para o outro. O que passa:

| Ação | Quadros fora |
|---|---|
| `idle-loop`, `walk-loop`, `run-loop`, `yield`, `yield-loop` | nenhum |
| `attack` | punho D de lado, 57° no 13 (8, 9, 11–16): é a quebra do punho no corte; trancos de 41° (E, 7) e 37° (D, 14); a mão E gira 33° no 12, ao abrir a tampa |
| `hit` | trancos de 40° (E, 3) e 31° (D, 3), ao levantar a tampa em três quadros |
| `alert` | punho D de lado, 48° (12–24), com o braço esticado |
| `death` | punhos de lado enquanto a tampa roda debaixo das mãos: D 58° (15, 42–47), E 50° (45 e 46), e o D ao pousar (65–70); ombro D −88° (62 e 63); já deitada, os antebraços giram até E 101° e D 96° (65–80), de palma no chão |

## O que mudou em relação ao design
- `alert` segue o pedido de 24/12: já não toca nas chaves nem olha para o lado. O pedido dizia "a esquerda agarra o molho de chaves"; a
  mão esquerda segura a tampa, então é a tampa que se fecha diante das chaves.
- `death`: o molho pende a prumo até ela se dobrar e só abre no chão, à direita dela.
- Não há `work-loop`: fica para depois.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_FE1`, `FD1`, `TE1`, `TD1` | `mixamorig:Hips` | metade de cima da saia: abre com a coxa |
| `sec_saia_FE2`, `FD2`, `TE2`, `TD2` | o `…1` do mesmo lado | metade de baixo: atrasa e encurta (escala) para a barra pousar |
| `sec_veu` | `mixamorig:Neck` | queda do véu: segue as costas, voa na corrida |
| `sec_chaves` | `mixamorig:Hips` | molho: pêndulo, por fora da saia; na rendição, preso debaixo da mão esquerda |
| `sec_arma` | `mixamorig:RightHand` | cutelo; solto na `death` e no `yield` |
| `sec_tampa` | `mixamorig:LeftHand` | tampa; solta na `death` e no `yield` |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida para lã grossa, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma` nem em `sec_tampa`. Na saia, prefira o movimento gravado: ele já desvia da perna.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*` | 2,8 / 0,7 / 0,6 / 0,07 | 0,5 / 0,1 / 0,7 / 0,3 |
| `sec_veu` | 1,2 / 0,5 / 0,6 / 0,02 | 0,3 / 0,08 / 0,3 / 0,3 |
| `sec_chaves` | 0,5 / 0,3 / 1,0 / 0,02 | 0,15 / 0,05 / 0,1 / 0,2 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_saia_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,6 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Os arquivos foram reabertos no Blender; não foram testados dentro de Godot, Unity ou three.js.

Todo `sec_*` tem giro, posição e escala gravados em todas as ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação
da anterior. Não filtre esses canais na importação. (No `yield` e no `yield-loop` da `_leve.glb` faltam só os que nunca saem da posição de descanso, em ação nenhuma: não há nada a herdar.)

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*
  (vem ligado), senão os canais parados dos `sec_*` somem. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `guiomar-nunes.001|attack`; marque *Loop Time* nas que acabam em `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a tampa e o cutelo não saem da mão e a saia não se mexe.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert`, `yield` e `death`,
  `setLoop(THREE.LoopOnce)`; em `yield` e `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Do alerta à luta**: do quadro 13 do `alert` (0,40 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

**Peso da leve:** `guiomar-nunes_leve.glb` tem 1,04 MB; em 32 bits teria 1,43. `comum/encolher.py` guarda os giros em 16 bits (padrão do glTF) e, só no `yield` e no `yield-loop`, tira as chaves que a
interpolação refaz a menos de 0,1 mm e os canais que nunca saem do descanso, em nenhuma ação. Conferido em todos os quadros e em três instantes entre eles: nenhum vértice se afasta mais de 0,36 mm da versão em 32 bits
(0,17 nas ações antigas). Malha, pesos e imagens são os mesmos bytes. Os outros três arquivos continuam em 32 bits.

## O que se perde no Mixamo
O `guiomar-nunes_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, a saia, o véu, as chaves, o cutelo e a tampa vão presos ao osso-pai: sem balanço, a perna fura a saia, e na morte nada cai.
As ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/guiomar-nunes`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/guiomar-nunes   DESTINO=personagens/guiomar-nunes
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/guiomar-nunes/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/guiomar-nunes/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c guiomar-nunes $v; done; done
# 3. só se a malha mudou: tabela nova do avesso do pano
rm personagens/guiomar-nunes/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM casca $TRAB                               # grava acerto_casca.json; pede mais de 6 GB de memória livre
# 4. ações, já com a tabela
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM bracos $TRAB                              # cotovelo, ombro e punho dentro do alcance humano
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
# 5. só na leve: giros em 16 bits e chaves ralas nas duas da rendição, para caber em 1,2 MB (o passo 4 volta a gravar tudo)
python3 personagens/camponeses/comum/encolher.py $DESTINO/guiomar-nunes_leve.glb $DESTINO/guiomar-nunes_leve.glb yield=.1 yield-loop=.1
# 6. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/guiomar-nunes
python3 estudio/inspecionar_glb.py personagens/guiomar-nunes leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5 e o 6. Se foi o `idle-loop`, resolva
  todas: as outras saem dele.

`acerto_casca.json` recua no descanso o avesso da saia, até 32 mm, para ele não furar a frente na dobra (`comum/casca.py`). As prévias com
`_alto` (`attack`, `alert` e `death`) são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
