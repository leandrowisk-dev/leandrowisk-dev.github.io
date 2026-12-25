# Sancha Rodrigues: animação

Dez ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–97 | 3,20 | sim | 0 | ave parada no raso: quase só respira, dois dedos correm as penas das flechas; a cabeça deita para ouvir no 30 e só depois olha, 47–62 |
| `walk-loop` | 1–31 | 1,00 | sim | **1,40 m/s** | pé D apoia no 1, pé E no 16; tronco quieto, arco na diagonal |
| `walk_back-loop` | 1–29 | 0,93 | sim | **−0,90 m/s** (para trás) | recua de frente para o inimigo, de perfil, flecha na corda a meia puxada; pé D apoia no 1, pé E no 15, a ponta primeiro e depois o calcanhar; olhos e flecha não largam o alvo |
| `run-loop` | 1–19 | 0,60 | sim | **3,30 m/s** | pé D apoia no 1, pé E no 10; arco deitado ao longo da corrida, a direita tapa a boca da aljava |
| `attack` | 1–50 | 1,63 | não | 0 (pé D recua e volta) | a flecha aparece na mão no 4; sai da aljava 5–10; encaixa no 14; puxa 15–20; **dispara no 22 (0,70 s)**; a corda para no 26; baixa o arco 28–38; volta 39–50; cancelável do 28 |
| `hit` | 1–16 | 0,50 | não | 0 | encolhe o pescoço, vira o ombro E à pancada e recolhe o arco ao peito no 5; um passo curto para trás |
| `alert` | 1–37 | 1,20 | não | 0 | avistou-o: a cabeça vira de estalo no 4–5, o corpo encolhe e o pé D recua 33 cm; **pose forte no 13**, arco erguido para o inimigo e dois dedos da direita a apontá-lo; segura até o 22; volta 23–37 |
| `death` | 1–76 | 2,50 | não, segure o fim | 0 | recua um passo 2–8 e fica numa perna só, muito direita; a mão E abre no 10 e o arco cai, bate no 20 e para no 32; o joelho E cede 15–24; anca no chão no 24, mão E no 26, costas no 32, cabeça no 34; braço D estendido além da cabeça no 39; a mão E acha a trança 45–57; a cabeça cai para a esquerda no 64; tudo parado do 67 |
| `yield` | 1–66 | 2,17 | não | 0 | rende-se: estende o arco para o lado esquerdo, abre os dedos e **solta-o no 18**; a ponta de baixo toca o chão no 27 (0,87 s), **o arco cai inteiro no 37 (1,20 s, som)** e para no 43; a direita afasta-se da aljava, bem aberta |
| `yield-loop` | 1–181 | 6,00 | sim | 0 | rendida, com o peso numa perna só e o pescoço esticado: ainda escuta; a cabeça vai 24° para um lado e 30° para o outro, a medir a distância até a borda, e volta a ele; o arco fica no chão |

## `attack`: o tiro
No quadro 22 (0,70 s) a flecha da mão some, em degrau (escala 0,001), e é aí que o jogo cria a dele, `props/flecha.glb`, com a **posição de `sec_arma`
e o giro de `sec_arma` mais 90° em X local** nesse quadro: a origem é a mesma, o entalhe da corda, e não há salto. Os 90° são precisos porque o osso aponta para a ponta com +Z
e o arquivo da flecha com +Y; sem eles ela nasce atravessada. Em Godot: `flecha.global_transform = osso * Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3.ZERO)`, com `osso` = a pose
global de `sec_arma` sem a escala (`orthonormalized()`).

| No 22 | Blender | `.glb` (metros) |
|---|---|---|
| Entalhe | (−46, −120, 1464) mm | (−0,046; 1,464; 0,120) |
| Ponta, 650 à frente | (−46, −770, 1461) mm | (−0,046; 1,461; 0,770) |
| Direção | (0; −1; 0), nivelada | (0; 0; 1) |

A flecha é romba e derruba sem furar. Velocidade sugerida: 35 m/s. Com alvo, aponte do entalhe para ele. A corda acompanha os dedos do 14 ao 21, com 500 mm
de puxada no 20 e no 21: cotovelo direito na linha da flecha (8° de lado, 14° acima), ombro baixo, mão junto ao rosto. Fora do 4 ao 21 a flecha está
escondida, com a escala gravada, em todas as ações menos no `walk_back-loop`, em que está sempre na corda: não filtre os canais de escala.

## `walk_back-loop`: recuar com o arco pronto
Ela fica virada para o alvo e a raiz anda **para trás** a 0,90 m/s (em +Y no Blender, −Z no `.glb`, com o personagem a olhar para +Z). Noutra velocidade, mude o `speed_scale` na mesma razão. As misturas abaixo são valores de partida, não testados na engine.
O pé esquerdo vai à frente, do lado do inimigo, menos do 12 ao 22, em que passa até 23 cm para trás do direito, como numa marcha normal. O tronco quase não mexe, só respira com o passo; a flecha vai nivelada, a 1,32 m do chão, em frente (3° para a direita dela), com 230 mm de puxada.
- **Entrar**, vindo de `idle-loop`, `walk-loop` ou `alert`: mistura de 0,20 s. Durante a mistura a flecha cresce do nada, porque está escondida pela escala; se isso se vir, comece por `attack` 1–14, que
  tira a flecha da aljava, e do 14 (0,43 s) passe para aqui com 0,12 s.
- **Atirar**: entre em `attack` no **15 (0,47 s)**, com mistura de 0,10 s: a flecha já está na corda e o tiro sai no 22, 0,23 s depois.
- **Parar**: `idle-loop`, com mistura de 0,20 s.

## `yield` e `yield-loop`: a rendição
A ferramenta é o arco (`sec_arco`, com `sec_arco_cima`, `sec_arco_baixo` e `sec_corda`). Sons: a ponta aos 0,87 s, baixo; **o baque aos 1,20 s**. A flecha da mão fica escondida nas duas ações, como no `idle-loop`.

- **Entrar**: o `yield` parte de qualquer ponto do `idle-loop` (mistura de 0,15 a 0,20 s) e do fim do `hit` (sem mistura: é a mesma pose). De `walk-loop`, `run-loop` ou `attack`, passe
  primeiro pelo `idle-loop`. Toque-o uma vez só (`LoopOnce`, `clampWhenFinished`).
- **Ficar**: o último quadro do `yield` é o primeiro do `yield-loop`, em todos os ossos. Emende **sem mistura**. O laço tem 6,0 s, fecha sem salto e pode repetir quanto for preciso.
- **O arco no chão**: parado no laço, à esquerda dela, a 13 cm do pé mais próximo, com 1,3 m de comprido para esse lado. Se alguém for passar por ali, tire-lhe a colisão.
- **Voltar ao `idle-loop`, se o jogo precisar**: não misture. A mistura traria o arco do chão a voar para a mão.
  Há três saídas: (1) tocar o `yield` ao contrário, de preferência com a câmera noutro lado; (2) cortar para o `idle-loop` num quadro em que ela não se veja; (3) esconder a ferramenta (escala 0 em `sec_arco`,
  por cima da animação) e deixar no chão uma cópia solta, `props/`, na posição que o osso tem no laço; depois misturar 0,25 s, já de mãos vazias.
- **Se ela morrer rendida**: a `death` começa com a ferramenta na mão, e o mesmo aviso vale.

## Flecha solta
`props/flecha.glb` (138 triângulos, 102 KB) e `props/flecha_leve.glb` (47, 20 KB) já têm a pintura final: a malha é a mesma e os texels são os do atlas dela, recortados sem reamostrar, num material só. Origem, eixo
e tamanho não mudaram. Refaça-as com `python3 personagens/sancha-rodrigues/flecha_solta.py` sempre que o atlas mudar. Os outros avulsos de `props/` continuam com a pintura de rascunho.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao arco (até 3) | Perna através da túnica (até 5) | Arco e flecha no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,0 / 1,0 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,0 / 0,0 | 0,0 / 0,1 | 0 / 0 | não | 0,0 |
| `walk_back-loop` | 0,0 / 0,0 | 0,1 / 0,3 | 1,3 / 0 | não | 0,0 (ciclo) |
| `run-loop` | 0,0 / 0,0 | 0,1 / 0,5 | **13 no 4** / 0 | não | 0,0 |
| `attack` | 0,1 / 0,1 | 0,3 / 1,1 | 1,3 / 0 | a corda atravessa o punho e a manga E em 10, 11, 14, 22 e 34 | 0,1 |
| `hit` | 0,0 / 0,0 | 0,1 / 1,0 | 0 / 0 | flechas da aljava na manga D, até 43 mm (4–9); o braço tapa a 52° | 0,1 |
| `alert` | 0,0 / 0,1 | 0,4 / 1,2 | 0 / 0 | não | 0,1 |
| `death` | 0,0 até cair | 0,0 / 1,5 até largar | ver abaixo | não | 0,1 no começo |
| `yield` | 0,2 / 0,2 | 0,1 / 1,0 até largar | 0 / 0 | não, 1 a 3 acima do chão | 0,1 no começo |
| `yield-loop` | 0,0 / 0,0 | sem arco | 0 / 0 | não | 0,0 (ciclo) |

O que sobra:
- `attack`: no parado a corda fica do lado de fora do braço, e no tiro do lado de dentro. Ao trocar de lado, com o arco a rodar na mão, ela cruza o punho e a
  manga por um ou dois quadros. Pela mesma razão, a flecha passa pela lâmina de cima entre o 13 e o 14, ao encaixar.
- `death`: ao sentar e rolar (24–31) o pano de trás fica debaixo dela, até 161 mm dentro do chão; deitada, a barra da frente fica 16 (21 na leve) e a
  manga direita 15. Com a cabeça caída para o lado, a raiz da trança entra 40 atrás do pescoço, onde não se vê. Sentada, a coxa entra na túnica até 40, por baixo dela.
- O avesso da túnica aparece em manchas de até 5 cm² na corrida e 13 cm² ao sentar, na `death`.
- Não há osso de olho: o olhar é a cabeça.
- O verso das três penas da flecha da mão estava 14 mm fora do lugar e parecia três lâminas escuras soltas. Foi posto a 0,8 mm da pena, na cheia e na leve, no `.glb` e no `.fbx`: só esses vértices
  mudaram (48 e 24). A causa era `acerto_casca.json`, que recuava o avesso de uma ferramenta que não dobra; `casca_fora` na ficha impede que volte. O `sancha-rodrigues_mixamo.fbx` ainda tem o defeito.

O que pende, no pior quadro:

| Ação | Trança: a mais alta (° do horizonte) | Aljava | Comentário |
|---|---|---|---|
| `idle-loop` | −82 | −62 | passo de até 8 mm |
| `walk-loop` | −72 | −55 | |
| `walk_back-loop` | −58 | −58 | corre 9 mm mais longe das costas, para não entrar nelas na leve |
| `run-loop` | −27 | −52 | voa para trás, sem passar do horizonte |
| `attack`, `hit`, `alert` | −51, −60, −37 | −54 | a trança encosta nas costas; no tiro, até 3 mm dentro delas |
| `yield`, `yield-loop` | −74 | −61 | a trança encosta nas costas: até 2,5 mm dentro delas na leve, 0 na cheia |
| `death` | acima do horizonte só do 30 ao 35, a dar a volta por cima do ombro E | −20 | do 36 em diante deitada no peito; parada do 67 |

## Braços dentro do alcance humano
Mão presa ao cabo e nada atravessado não provam que a pose é possível. `python3 $ANIM bracos $TRAB` mede cada quadro no referencial do peito
(`comum/bracos.py`): braço cruzado até 45° além da frente; cotovelo até 75° acima do ombro e sempre abaixo dele com a mão baixa; giro do úmero de −80° a
90°; antebraço até 85°; punho de −75° a 80° na dobra e de −45° a 32° de lado; mão até 60° torcida sobre o antebraço; cotovelo fechado até 145°. Conta
também a junta que salta: mais de 30° de mudança de passo num quadro, ou mão que gira mais de 30° sobre o antebraço de um quadro para o outro. O que passa:

| Ação | Quadros fora |
|---|---|
| `idle-loop`, `walk-loop`, `run-loop`, `hit`, `yield`, `yield-loop` | nenhum |
| `attack` | punho D 48° de lado no 9, ao tirar a flecha |
| `alert` | só o tranco de estender o braço: 31° (D, 12) |
| `death` | o cotovelo E sobe à altura do ombro no 29, com ela a rolar por cima da mão pousada |

Na `death` os braços soltos são animados pelas juntas, e não pela mão (`comum/articulado.py`): assim o corpo rola sem torcer o ombro.

## O que mudou em relação ao design
- `attack`: na mira, o arco e o entalhe ficam 50 mm mais perto dela do que no design, com a mesma puxada, para o cotovelo caber na linha da flecha sem subir o ombro.
- `death`: nenhuma flecha desliza da aljava, porque nenhuma delas tem osso. A aljava roda 30° no cinto e pousa ao lado dela.
- `acerto_casca.json` recua no descanso o avesso da túnica, até 32 mm. Só posição de vértice: triângulos, UV e pesos não mudam.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a flecha da mão: origem no entalhe, +Z para a ponta; escondida pela escala |
| `sec_arco` | `mixamorig:LeftHand` | o arco: preso à mão, roda nela no tiro; solto na `death` e no `yield`, parado no chão no `yield-loop` |
| `sec_arco_cima`, `sec_arco_baixo` | `sec_arco` | as lâminas vergam com a corda, 13° na puxada cheia |
| `sec_corda` | `sec_arco` | o meio da corda: nos dedos do 14 ao 21, vibra e para no 26 |
| `sec_aljava` | `mixamorig:Hips` | balança no cinto; roda até o chão na `death` |
| `sec_tranca1`, `2`, `3` | `mixamorig:Head`, em cadeia | corda com peso, que encosta nas costas; a pena vai no `3` |
| `sec_saia_FE1`, `sec_saia_FD1` | `mixamorig:Hips` | pano da frente: abre com a coxa |
| `sec_saia_T1` | `mixamorig:Hips` | pano de trás: balança com atraso |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma`, `sec_arco*` nem `sec_corda`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_tranca*` | 0,6 / 0,4 / 1,0 / 0,02 | 0,2 / 0,05 / 0,1 / 0,2 |
| `sec_saia_*` | 2,4 / 0,6 / 0,6 / 0,05 | 0,4 / 0,1 / 0,6 / 0,3 |
| `sec_aljava` | 3,0 / 0,7 / 0,5 / 0,05 | 0,5 / 0,1 / 0,7 / 0,5 |

A trança precisa de uma cápsula de colisão nas costas (`Spine1` a `Neck`, raio 0,11). No Unity com Magica Cloth 2: *BoneCloth* com `sec_tranca1` e os
três `sec_saia_*` como raízes, coxas e costas como *Capsule Collider*, *Gravity* 0,6 e *Damping* 0,5.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Os arquivos foram reabertos no Blender; não foram testados dentro de Godot, Unity ou three.js.

Todo `sec_*` tem giro, posição e escala gravados em todas as ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação
da anterior. Não filtre esses canais na importação. (No `yield` e no `yield-loop` da `_leve.glb` faltam só os que nunca saem da posição de descanso, em ação nenhuma: não há nada a herdar.)

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*
  (vem ligado), senão os canais parados dos `sec_*` somem. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `sancha-rodrigues.001|attack`; marque *Loop Time* nas que acabam em `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles o arco não verga, a corda não acompanha a mão e, na `death`, o arco não cai.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert`, `yield` e `death`,
  `setLoop(THREE.LoopOnce)`; em `yield` e `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Do alerta à luta**: do quadro 13 do `alert` (0,40 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

**Peso da leve:** `sancha-rodrigues_leve.glb` tem 1,03 MB; em 32 bits teria 1,37. `comum/encolher.py` guarda os giros em 16 bits (padrão do glTF) e, só no `yield` e no `yield-loop`, tira as chaves que a
interpolação refaz a menos de 0,1 mm e os canais que nunca saem do descanso, em nenhuma ação. Conferido em todos os quadros e em três instantes entre eles: nenhum vértice se afasta mais de 0,45 mm da versão em 32 bits
(0,16 nas ações antigas). Malha, pesos e imagens são os mesmos bytes. Os outros três arquivos continuam em 32 bits.

## O que se perde no Mixamo
O `sancha-rodrigues_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, a túnica, a trança, a aljava, o arco e a flecha vão presos ao osso-pai: a
corda não puxa, o arco não cai e a flecha está sempre na mão. As ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/sancha-rodrigues`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/sancha-rodrigues   DESTINO=personagens/sancha-rodrigues
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/sancha-rodrigues/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/sancha-rodrigues/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c sancha-rodrigues $v; done; done
# 3. só se a malha mudou: tabela nova do avesso do pano
rm personagens/sancha-rodrigues/acerto_casca.json      # antes de tudo: com a tabela velha, o `base` para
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
python3 personagens/camponeses/comum/encolher.py $DESTINO/sancha-rodrigues_leve.glb $DESTINO/sancha-rodrigues_leve.glb yield=.1 yield-loop=.1
# 6. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/sancha-rodrigues
python3 estudio/inspecionar_glb.py personagens/sancha-rodrigues leve
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5 e o 6. Se foi o `idle-loop`, resolva
  todas: as outras saem dele.

As prévias com `_alto` (`attack`, `alert` e `death`) são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
