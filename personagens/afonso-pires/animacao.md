# Afonso Pires: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–85 | 2,80 | sim | 0 | pronto a correr: o peso passa de um pé ao outro, a cabeça salta de um ponto a outro, a esquerda sopesa a pedra duas vezes |
| `walk-loop` | 1–29 | 0,93 | sim | **1,20 m/s** | pé D apoia no 1, pé E no 15; passo miúdo, meio curvado |
| `run-loop` | 1–19 | 0,60 | sim | **2,85 m/s** | pé D apoia no 1, pé E no 10; corre agachado, a esquerda segura a pedra e a aba da capa ao peito |
| `attack` | 1–54 | 1,77 | não | 0 (um passo à frente e volta) | larga o malhete e arma a volta 5–10; gira a funda por cima da cabeça 11–19; **dispara no 20 (0,63 s)**; agacha-se 24–32; pedra nova na mão E no 35, no malhete no 44; volta 45–54 |
| `hit` | 1–16 | 0,50 | não | 0 | encolhe-se na capa, ombro D à frente, salta 12 cm para trás; pose no 6 |
| `alert` | 1–37 | 1,20 | não | 0 | avistou-o: cabeça e susto no 4–5; **pose forte no 13 (0,40 s)**, agachado, a esquerda a apontar o inimigo e a direita com a funda erguida; segura até o 22; volta 23–37 |
| `death` | 1–76 | 2,50 | não, segure o fim | 0 | larga a funda, mão E no 4 e mão D no 9; tropeça na barra da capa 16–20; o capuz sai para trás 17–23; joelho no 24, mãos no 29, peito e cara no 35, cotovelos no 39; a capa pousa 34–43; a cara vira para a esquerda até o 51; tudo parado do 55 |

## `attack`: o tiro
No quadro 20 (0,63 s) a pedra da funda some, em degrau (escala 0,001), e é aí que o jogo cria a dele, `props/pedra.glb`, na **posição de `sec_pedra`** nesse quadro.

| No 20 | Blender | `.glb` (metros) |
|---|---|---|
| Pedra | (−871, −329, 1671) mm | (−0,871; 1,671; 0,329) |
| Direção | (0; −1; 0), em frente | (0; 0; 1) |

A pedra sai 87 cm à direita do centro dele, porque a funda está esticada: aponte da pedra para o alvo, e não em paralelo à frente do personagem. Velocidade sugerida: 30 m/s.
A pedra volta a aparecer no 35, dentro da bolsa. Não filtre os canais de escala.

## `death`: o que cai e para
A funda bate no chão no 20 e para no 40; a pedra sai do malhete no 20, rola uns 30 cm e para no 31. A bolsa escorrega para o lado e para no 55. A capa para no 43.
O capuz, já fora da cabeça, perde a altura e deita-se nas costas entre o 31 e o 46 (giro e escala de `sec_capuz`): no fim, a borda fica no máximo a 76 mm do pano por baixo na cheia e 88 na leve, sem entrar na capa.
No chão, as duas cordas cruzam-se: a de largar cai por cima da outra.
O corpo descansa de verdade no chão. Ponto mais baixo de cada parte no último quadro, medido no `.glb` com `comum/pouso.py` (mm):

| Versão | Cabeça | Cotovelo E / D | Mão E / D | Pé E / D | Bacia |
|---|---|---|---|---|---|
| cheia | 2 | 3 / 4 | −2 / 4 | 7 / 15 | 14 |
| leve | 6 | 5 / 10 | −4 / 2 | 8 / 16 | 16 |

Está de bruços: os 114 mm que a ferramenta dá para as costas são a espessura do peito.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão D à funda (até 3) | Perna fora da capa | Funda no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,1 / 0,1 | 0,4 / 0,7 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,2 / 0,2 | 0,2 / 0,9 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,2 / 0,2 | 0,3 / 0,3 | 64 / 63 no 5 | não | 0,0 |
| `attack` | 1,2 / 1,2 | 1,1 / 1,9 | 0 / 0 | não | 0,1 |
| `hit` | 0,1 / 0,1 | 0,2 / 0,9 | 2,3 / 0 | não | 0,0 |
| `alert` | 0,5 / 0,5 | 0,4 / 1,4 | 43 / 39 no 19 | não | 0,0 |
| `death` | — (tropeça) | 0,3 / 1,0 até largar | ver abaixo | não | 0,0 no começo |

Calça à frente da túnica (pior quadro, cm² vistos de −50° a 50°, a 10° e a 52°; a meta é 5):

| Versão | `run-loop` | `death` 15–34 | Demais ações |
|---|---|---|---|
| cheia | 2,9 no 13 (eram 52) | 0 (eram 64) | 0 |
| leve | 0,8 no 5 (eram 26) | 1,1 no 24 (eram 25) | 0,2 |

A correia, nas costas, fica a 5 mm da prega mais alta da capa e até uns 30 mm do fundo das pregas (iam a 53), em todas as ações.

O que sobra:
- Funda solta (`attack` 22–38, `death` 6 em diante): cada corda tem dois ossos, e por isso uma dobra só, no meio. A dobra fica abaixo de 26°, encurtando a corda até 20% por escala
  igual nos seus ossos. Para ser curva de verdade, a passagem de pesos no meio da corda (80 mm) tinha de ser mais larga: é do modelo.
- `death`, cheia: a ponta da correia sobra uns 5 cm para fora da presilha da bolsa tombada. É dos pesos da última secção (89% bolsa, 11% bacia), que são do modelo.
- `run-loop` e `alert`: "perna fora da capa" é o joelho esquerdo a empurrar a aba da frente. Na corrida ele sai pela aba de lado; não há osso de pano na frente que o acompanhe.
- `attack`: na leve, a mão esquerda roça a capa em um quadro (8). A funda solta passa a 20 do chão no 34, sem tocar.
- `death`: a mão direita entra 15 no chão ao bater (32) e as pontas dos dedos esquerdos quase nada; a capa e a correia ficam 14 a 27 dentro do chão por baixo do peito,
  onde não se vê. Quando a aba abre para o lado (34–38), vê-se o avesso da capa, que é pintado.
- Chocalho e faca não têm osso próprio: vão com o cinto e não balançam nem caem sozinhos.
- Não há osso de olho: o olhar é a cabeça.

O que pende: a bolsa fica no máximo a −58° do horizonte (`run-loop`) enquanto ele está de pé, e a −19° quando escorrega na `death`.

## Braços dentro do alcance humano
Mão presa à funda e nada atravessado não provam que a pose é possível. `python3 $ANIM bracos $TRAB` mede cada quadro no referencial do peito
(`comum/bracos.py`, onde estão os limites) e conta também a junta que salta de um quadro para o outro. O que passa:

| Ação | Quadros fora |
|---|---|
| `idle-loop`, `walk-loop`, `run-loop`, `hit`, `alert` | nenhum |
| `attack` | só a velocidade do braço D no disparo: 32° de mudança de passo no 20 (limite 30) |
| `death` | ombro E rodado 89° para fora do 33 ao fim (limite 80): é o braço de quem está de bruços com o cotovelo e a palma no chão |

## O que mudou em relação ao design
- `death`: 76 quadros, e não 72, para a capa pousar depois do corpo. O pé prende na barra só na atuação: a barra não fica presa ao sapato.
- `acerto_casca.json` recua no descanso o avesso da capa e da camisa, até 32 mm; e `camisa_sob_a_capa`, em `animacao.py`, recolhe até 21 mm da camisa no ombro
  esquerdo, para ela não furar a capa quando o braço sobe. Só posição de vértice: triângulos, UV e pesos não mudam.
- `acerto_panos.py` e a sua tabela `acerto_panos.json`, também só posição: a calça recolhe-se até 60 mm onde a túnica a tapa e a túnica sai até 18 mm, para a coxa erguida não a atravessar;
  a correia chega-se à capa nas costas; na leve, o canto levantado do remendo desce até à capa. As ações continuam resolvidas contra a malha de antes (`guarda_antes`): nenhum braço mudou.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_arma` | `mixamorig:RightHand` | a funda, começando pelas duas cordas presas à mão; solta na `death` |
| `sec_funda_2` | `sec_arma` | metade de baixo da corda presa |
| `sec_funda_malha` | `sec_funda_2` | o malhete: na palma esquerda quando parado |
| `sec_funda_solta1`, `2` | `sec_funda_malha`, em cadeia | a corda de largar: presa à mão direita até o 19 do `attack`, depois voa |
| `sec_pedra` | `sec_funda_malha` | a pedra: some pela escala do 20 ao 34 do `attack`; rola na `death` |
| `sec_bolsa` | `mixamorig:Hips` | pêndulo com peso |
| `sec_capuz` | `mixamorig:Neck` | segue a cabeça; cai para trás e achata-se nas costas na `death`, com escala desigual nos três eixos |
| `sec_capa_T1`, `T2` | `mixamorig:Spine2`, em cadeia | pano das costas: balança com atraso |
| `sec_capa_E1`, `E2` | `mixamorig:Spine2`, em cadeia | aba esquerda: abre com a coxa |

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine.
Desligue nas outras ações, e nunca ponha mola em `sec_arma`, `sec_funda*`, `sec_pedra` nem `sec_capuz`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_capa_*` | 2,0 / 0,5 / 0,7 / 0,06 | 0,3 / 0,1 / 0,5 / 0,3 |
| `sec_bolsa` | 1,5 / 0,4 / 1,0 / 0,08 | 0,2 / 0,1 / 0,3 / 0,3 |

A capa precisa de cápsulas de colisão nas coxas (raio 0,10) e nas costas (`Spine` a `Spine2`, raio 0,14). No Unity com Magica Cloth 2: *BoneCloth* com `sec_capa_T1` e
`sec_capa_E1` como raízes, as mesmas cápsulas como *Capsule Collider*, *Gravity* 0,7 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Os arquivos foram reabertos no Blender; não foram testados dentro de Godot, Unity ou three.js.

Todo `sec_*` tem giro, posição e escala gravados em todas as ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação
da anterior. Não filtre esses canais na importação.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos. Na importação, desligue *Remove Immutable Tracks*
  (vem ligado), senão os canais parados dos `sec_*` somem. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `afonso-pires.001|attack`; marque *Loop Time* nas que acabam em `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*: sem eles a funda não gira, a pedra não some e a capa vira tábua.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s. Cancele o `attack` só depois do 24, e a partir do 45 se a próxima ação precisar da pedra na funda.
- **Do alerta à luta**: do quadro 13 do `alert` (0,40 s) emende direto em `run-loop` ou `attack`, com mistura de 0,12 a 0,15 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `afonso-pires_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, a capa, o capuz, a bolsa e a funda vão presos ao osso-pai: a funda não gira, a pedra não
sai dela e o capuz não cai. As ações daqui não passam pelo Mixamo.

## Regerar
Da raiz do repositório, nesta ordem. Os três nomes:
- `TRAB`: pasta de trabalho vazia, fora do git (malhas `.blend` e uma pose `.npz` por ação; cerca de 40 MB);
- `MAPAS`: a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/afonso-pires`;
- `DESTINO`: onde saem os quatro arquivos; a pasta do personagem, ou outra para comparar antes de trocar.

```
bash estudio/setup.sh
export MAT_TRABALHO=/caminho/mat  TRAB=/caminho/trab  TMP_IMG=/caminho/tmp
MAPAS=$MAT_TRABALHO/final/afonso-pires   DESTINO=personagens/afonso-pires
MAT=personagens/camponeses/comum/materiais.py   ANIM=personagens/afonso-pires/animacao.py

# 1. malha e pesos: regrava os cinco arquivos SEM textura e SEM ações; siga até o fim
python3 personagens/afonso-pires/modelo.py
# 2. texturas, também no _mixamo.fbx
for v in cheia leve; do for c in base pintar aplicar; do python3 $MAT $c afonso-pires $v; done; done
# 3. só se a malha mudou: tabelas novas do avesso e do acerto dos panos
rm personagens/afonso-pires/acerto_casca.json personagens/afonso-pires/acerto_panos.json      # antes de tudo: com as tabelas velhas, o `base` para
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM casca $TRAB                               # grava acerto_casca.json; pede mais de 6 GB de memória livre
python3 personagens/afonso-pires/acerto_panos.py $TRAB  # grava acerto_panos.json: túnica, correia e remendo
# 4. ações, já com as tabelas
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM bracos $TRAB                              # cotovelo, ombro e punho dentro do alcance humano
python3 $ANIM exportar $TRAB $MAPAS $DESTINO
# 5. prévias e conferência
python3 $ANIM gifs $DESTINO $TMP_IMG
python3 $ANIM imagens $DESTINO $TMP_IMG
python3 estudio/inspecionar_glb.py personagens/afonso-pires
python3 estudio/inspecionar_glb.py personagens/afonso-pires leve
python3 personagens/camponeses/comum/pouso.py afonso-pires     # na `death`: cabeça, cotovelos e mãos no chão
```
Atalhos:
- só a textura mudou: `pintar` e `aplicar` (com ações no arquivo, `aplicar` troca só as imagens);
- só uma ação mudou: passo 4, com o nome dela no fim de `resolver` e de `medir`, no mesmo `TRAB`; depois o 5. Se foi o `idle-loop`, resolva
  todas: as outras saem dele.

As prévias com `_alto` (`attack`, `alert` e `death`) são vistas a 52°; as poses-chave das duas versões estão em `rig_teste.png`.
