# Catarina Esteves: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (64 ossos). Descanso em T-pose.
O tempo do quadro q é (q − 1) / 30 s. Nos ciclos, o último quadro repete o primeiro.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 1–97 | 3,20 | sim | 0 | balança de um pé ao outro; baixa os olhos para o cordel 54–68 |
| `walk-loop` | 1–29 | 0,93 | sim | **0,73 m/s** | pé D apoia no 1, pé E no 15; bamboleia para o lado do pé que apoia |
| `run-loop` | 1–19 | 0,60 | sim | **2,07 m/s** | pé D apoia no 1, pé E no 10; pá só na direita, a esquerda rema |
| `attack` | 1–40 | 1,30 | não | 0 (pé E avança 35 cm e volta) | puxa a pá para trás do ombro D 1–8; investe com o pé E e **varre 10–14**, da direita para a esquerda dela; **acerta no 12 (0,37 s)**; a pá para na linha dos olhos, à esquerda, e a mão E larga o cabo e abre 14–24; recua o pé 22–28; cancelável do 23 |
| `hit` | 1–19 | 0,60 | não | 0 | leva para trás 3–6 e apara com a pá; o corpo volta à frente no 10 |
| `alert` | 1–36 | 1,17 | não | 0 | susto: ombros sobem e o peso vai para trás até o 5 (0,13 s); **pose forte no 13 (0,40 s)**, "para aí!": braço E esticado, palma aberta para o inimigo, e a pá erguida acima do ombro D; segura até o 23; volta à guarda |
| `death` | 1–68 | 2,23 | não, segure o fim | 0 | o golpe dobra ela na barriga 2–6; larga a pá, que bate no chão no 16 (som); a mão D aperta a barriga do 8 em diante e a E varre o ar atrás a cada passo; passos para trás 5–8 e 10–13; o pé E foge no 17; a mão E chega ao chão no 24 e ela senta no 25 (som); costas no 30; **a nuca é a última, no 34**, com um quique de 1 cm, e a barra de trás da saia pousa junto; o meio da frente cai entre as canelas até o 38; as pernas esticam até o 57 e a saia para no 67 |

- **Golpe do `attack`:** um só, de chapa, na altura do ombro e da cabeça de um alvo de 1,80 m. Janela de dano nos quadros **11 a 13**. No 12 o centro da ponta da pá está
  a 1,49 m do chão (a face vai de 1,37 a 1,57) e 0,84 m à frente do ponto de partida; no 13 chega a 0,90, com a borda a 0,98. A ponta corre a 11 m/s. Ela não tira os olhos da frente.
  Começa a bater alvo entre 0,6 e 1,0 m; passo de aproximação antes disso fica com o jogo.
- **`alert`:** é o aviso de que ela viu o jogador, olhando para a frente do começo ao fim. Do quadro 13 em diante o jogo pode emendar em `run-loop` ou `attack`, com mistura de 0,12 a 0,20 s.
- **Guarda diferente do design:** o design pede a pá pendurada, baixa, ao lado da perna. Com as duas mãos na pega dele, isso torce o ombro direito a −117° (o limite humano é perto de −80°).
  Ela segura a pá à altura da cintura, junto à anca direita, com a ponta um pouco para cima.
- Pegas, em mm do pé do cabo: direita 195, esquerda 70. A pá só sai da mão direita na `death`.
- Na `death` ela termina de costas, com a mão direita no flanco, o braço esquerdo estendido e a pá ao lado do pé direito. Sem sangue.

## Medidas (pior quadro, mm, cheia / leve)

| Ação | Pé patina (até 2) | Mão ao cabo (até 3) | Perna através da saia (até 5) | Pá no corpo ou na roupa | Emenda com o parado |
|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,2 / 0,4 | 0 / 0 | não | 0,0 |
| `walk-loop` | 0,7 / 1,0 | 0,2 / 0,3 | 0 / 0 | não | 0,0 |
| `run-loop` | 0,1 / 0,5 | 0,1 / 0,4 | **7,7 / 8,6**, 3 quadros | não | 0,0 |
| `attack` | 0,2 / 1,0 | 0,4 / 1,1 | 0 / 0 | não | 0,0 |
| `hit` | 0,0 / 0,0 | 0,3 / 0,9 | 0 / 0 | não | 0,0 |
| `alert` | 0,0 / 0,0 | 0,3 / 0,8 | 0 / 0 | não | 0,0 |
| `death` | 0,0 / 0,0 | 0,1 / 0,3 até largar | **23 / 17** no 26 e 29, ao sentar; **0 / 0** do 57 ao 68 | não | 0,0 no começo |

Avesso da saia à vista onde deveria estar a face de fora, na pior de 12 vistas (cm², cheia / leve): `idle-loop` 1 / 0,5; `walk-loop` 2,5 / 2; `run-loop` **22 / 59**;
`attack` 1 / 2; `hit` 0,5 / 1; `alert` 0,5 / 1; `death` 7,4 / 6,4 (29 e 33).

**Pouso no fim da `death`** (`python3 personagens/camponeses/comum/pouso.py catarina-esteves [leve]`, mm entre o chão e o ponto mais baixo de cada parte, no `.glb`):

| | cabeça com o lenço | cotovelo E / D | mão E | ombro E / D | pés |
|---|---|---|---|---|---|
| cheia | **6** (era 171) | 1 / 28 | 2 | 68 / 88 | 1 / 1 |
| leve | **5** | 7 / 31 | 0 | 70 / 88 | 1 / 1 |

As costas largas e o manto a apoiam: por isso os ombros ficam a 7–9 cm. A mão direita encosta no manto, no flanco. O nó e as pontas do manto ficam presos debaixo dela e entram no chão, 35 mm na cheia e 6 na leve: não se vê.

O que pende (cheia / leve): cordel, pontas do manto e pontas do lenço, medidos em todos os quadros:

| | Acima do horizonte | Dentro do corpo ou da saia | Na pá |
|---|---|---|---|
| Cordel | nunca | `death` 20–28: até 38 / 22 mm na dobra da saia, 4 ou 2 quadros; 5 no `walk-loop`; 0 nas outras | não |
| Pontas do manto | só na `death`, deitada, com o corpo em cima delas | 0; na `death`, presas debaixo das costas | não |
| Pontas do lenço | sempre: são duas orelhas curtas de nó, tesas, que só tremem com a cabeça | até 2 mm | não |

Na `death` a laçada do cordel, que no modelo pende 5 cm à frente da faixa, desce até encostar nela (a 3 a 12 mm no 68; antes ficava em pé no ar). O cordel escorre pela saia, cai para o lado esquerdo dela, toca o chão no 26 e não se mexe mais do 60 em diante.

Ombros, cotovelos e punhos (`comum/bracos.py`): `idle-loop`, `walk-loop`, `run-loop`, `hit` e `alert` ficam dentro do alcance humano. Os polegares fecham em volta do cabo
em todas as ações. Fora do limite: `attack`, punho esquerdo de lado a 55° (limite 45°) no 10, 11 e 13, no tranco do golpe.
Na `death`, o punho esquerdo vai a 57° de lado no 4 e 5 e no 28 e 29, e o antebraço direito gira 93° no 4 (limite 85°), quando ela larga a pá. Os trancos dos braços nos quadros 2, 4 e 23 saíram:
nenhuma junta passa de 30° de um quadro para o outro. No `attack`, o braço esquerdo dá 36° no 12, que é o do acerto.

### O manto no ombro
O `base` ajusta a cópia de trabalho (`manto_com_a_manga`, em `animacao.py`), sem mudar triângulos, UV nem textura, nas duas versões e nos dois ombros:
- o manto leva os pesos da túnica e da manga que estão debaixo dele, com passagem mais larga na frente do ombro, para não se amarrotar na dobra;
- cada vértice do manto sai para fora o que faltava para a manga nunca o furar, até 12 mm na cheia e 20 na leve (na leve a manga também recua até 14). Os valores saíram de 72 poses das sete ações e estão em
  `acerto_manto.json`; se a malha mudar, o comando para e pede tabela nova;
- `ombro_afinado` (só o direito): com o braço cruzado à frente, a frente da cava subia por cima do manto e a borda saía em dentes (`attack` 10–15). A túnica e a manga se afinam ali, onde o manto sempre
  cobre (até 47 mm, liso em volta do braço), e a barra do manto dobra com menos quina. O que se vê agora é a barra do manto;
- `boca_por_dentro`: o avesso da boca das mangas recua até 8 mm. Ele furava a manga esquerda da cheia em dois riscos escuros, já no `idle-loop`;
- o verso escuro (`forro`) segue a face de fora.

`saia_de_baixo_recolhe` faz o mesmo na barra: o linho coberto pela lã leva os pesos dela e recua até 14 mm (30 no meio da frente e de trás). Saíram os pontos brancos da `death`, 23–31, e a lasca clara
que furava a barra da leve do 40 ao 68.

`remendo_por_cima` (só a cheia; a leve tem o remendo pintado na saia): a lã furava um quarto do remendo em riscos, já no `idle-loop`. Ele fica 3 a 7 mm por cima dela, e o corte some
nas sete ações; resta até 12% dele rente à lã na `death`, por volta do 40.

`senta_na_saia` (`death`, 24–31): os dois panos de trás eram espremidos entre a coxa e o chão e viravam do avesso (aba escura do 26 ao 28). Agora vão direto da pose do 24 à do 31 e a barra de trás fica fora do chão:
nesse trecho giravam até 65° num quadro; agora, no máximo 16°.

`_deita_saia` e `saia_assenta` (`death`, 27 em diante): a saia ficava armada em arco entre as pernas abertas. As pernas fecharam (tornozelos a 48 cm um do outro, eram 70), a parte de trás se estende no chão e o meio
da frente cai entre as canelas. Onde a canela ainda furava a lã, o pano cede e passa por cima. Altura da barra sobre o chão, em mm, igual do 57 ao 68:

| | De trás, em toda a largura | Da frente, no meio | Da frente, sobre as canelas | Perna fora do pano |
|---|---|---|---|---|
| cheia | até **28** (era 165) | **117 a 124** (era 239 a 255) | 152 a 207 | 0 |
| leve | até **28** (era 157) | **100 a 103** (era 235 a 249) | 152 a 207 | 0 |

Os braços são resolvidos contra a roupa de antes do ajuste (`guarda_antes`): por isso `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit` e `alert` têm exatamente os movimentos já aprovados.
O `_mixamo.fbx` não passa por isso e continua como estava.

Fraco ou simplificado:
- `run-loop`: o avesso da barra aparece por um ou dois quadros, mais na leve.
- `death`, 24–29: a saia sob o corpo passa por baixo do chão (até 150 mm, no 26) e a perna a atravessa até 23 mm por baixo, no lado em que ela se senta. Só se vê sem o chão. Na cheia, a base da mão direita afunda até 23 mm na saia do 24 ao 26, na coxa que sobe.
- `attack`, 11–13: na frente do ombro direito a barra do manto faz uma dobra em V de 1 a 2 cm, lisa. No ombro esquerdo, na `death`, 15–17, ainda há um bico de uns 2 cm.
- `death`, 30–33: de frente e rente ao chão, a barra de trás ainda está no ar (15 cm no 30, enquanto ela se deita); pousa no 34.
- `death`, leve, 34–40: a canela direita ainda toca a lã por dentro em um ou dois pontos (até 6 mm), um risco claro de 1 cm junto à linha da água.
- `death`: no linho da barra de trás, por dentro, há uma ou duas pontas escuras do avesso, de 1 cm.
- O cordel pende 5 cm à frente da faixa em todas as ações de pé: é o lugar dele no modelo. De perfil vê-se o vão.
- `death`, 19–26: o cordel tem um osso só e fica reto; enquanto ela senta, ele aponta para o lado, por cima da saia, 10° abaixo da horizontal no pior quadro.
- O alto do braço corre por dentro do manto (até 50 mm), como já é no descanso: não se vê.
- A saia dobra por oito ossos: cai em panos largos, sem amassado miúdo. Não há osso de olho nem de queixo: o olhar é a cabeça.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_saia_FE1`, `_FD1`, `_TE1`, `_TD1` | `mixamorig:Hips` | metade de cima da saia (frente e trás, esquerda e direita): abre com as pernas |
| `sec_saia_FE2`, `_FD2`, `_TE2`, `_TD2` | o `1` do mesmo canto | do joelho à barra encharcada: atrasa mais e para depressa; também encolhe e estica |
| `sec_manto` | `mixamorig:Hips` | as duas pontas do manto, nas costas |
| `sec_cordel` | `mixamorig:Hips` | cordel de nós, pendurado da faixa |
| `sec_lenco` | `mixamorig:Head` | as duas pontas do lenço |
| `sec_arma` | `mixamorig:RightHand` | a pá: parada na mão, solta na `death` |

Em `walk-loop`, `run-loop`, `attack`, `hit`, `alert` e `death` a saia é simulada (`comum/saia.py`) direto nesses oito ossos, com inércia, peso, contato com as
pernas e chão. Eles se deslocam até 90 mm nas ações de pé e 177 na `death`, com escala de 0,37 a 1,35 (0,17 no fundo da barra de trás, que achata no chão). Os 52 ossos Mixamo não mudaram.

Física de mola é opcional e só por cima de `idle-loop`, `walk-loop` e `run-loop`. Valores de partida, não testados numa engine. Desligue em
`attack`, `hit`, `alert` e `death`, e nunca ponha mola em `sec_arma`.

| Ossos | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_saia_*1` | 1,6 / 0,6 / 0,5 / 0,05 | 0,35 / 0,1 / 0,5 / 0,3 |
| `sec_saia_*2` | 1,0 / 0,5 / 0,8 / 0,06 | 0,25 / 0,1 / 0,3 / 0,2 |
| `sec_manto` | 0,9 / 0,4 / 0,6 / 0,03 | 0,2 / 0,1 / 0,3 / 0,3 |
| `sec_cordel` | 0,4 / 0,3 / 1,0 / 0,01 | 0,15 / 0,05 / 0,1 / 0,2 |
| `sec_lenco` | 1,4 / 0,5 / 0,4 / 0,02 | 0,3 / 0,1 / 0,6 / 0,3 |

No Unity com Magica Cloth 2: *BoneCloth* com os quatro `sec_saia_*1` como raízes, coxas e canelas como *Capsule Collider*, *Gravity* 0,5 e *Damping* 0,4.

## Tocar
Os `sec_*` já trazem o balanço gravado: a engine não precisa de física. Não testei os arquivos dentro de Godot, Unity ou three.js;
reabri a cheia e a leve no Blender, e quatro quadros de cada ação batem com o cálculo até 0,01 mm, no `.glb` e no `.fbx`.

Os `sec_saia_*` trazem chaves de **escala e de posição**. Não filtre esses canais na importação, senão a saia sai do lugar e as pernas aparecem.
Todo `sec_*` tem giro, posição e escala gravados nas sete ações, mesmo quando não muda: ao trocar de ação, o pano nunca herda a deformação da anterior.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione os ossos.
  Na importação, desligue *Remove Immutable Tracks* (vem ligado): ele apaga os canais parados dos `sec_*`, e o pano volta a herdar a escala da ação anterior.
  `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic*. As ações aparecem como `catarina-esteves.001|attack`; marque *Loop Time* nos três `-loop`.
  Em *Humanoid* os `sec_*` somem, a menos que marcados em *Animation > Mask*, e a `death` perde a pá caindo e a saia no chão.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `attack`, `hit`, `alert` e `death`,
  `setLoop(THREE.LoopOnce)`; em `death`, também `clampWhenFinished = true`.
- **Blender**: o importador de FBX liga os quatro `sec_saia_*2` ao osso-pai (*Connected*) e ignora a posição deles: desligue *Connected*, ou use o `.glb`.
- **Emendas**: `attack`, `hit` e `alert` começam e acabam na pose do quadro 1 do `idle-loop`. Ao acabar, emende sem mistura. Para
  cancelar no meio ou entrar em `walk-loop` e `run-loop`, misture 0,12 a 0,20 s.
- **Andar**: os ciclos ficam no lugar. Mova a raiz na velocidade da tabela; em outra velocidade, mude o `speed_scale` na mesma razão.

## O que se perde no Mixamo
O `catarina-esteves_mixamo.fbx` tem só os 52 ossos padrão e nenhuma ação. Lá, saia, manto, cordel, lenço e pá vão presos ao osso-pai:
sem balanço de pano e sem a pá cair na morte.

## Regerar
Da raiz do repositório. `TRAB` é uma pasta de trabalho vazia, fora do git; `MAPAS` é a pasta com `cheia/` e `leve/` que o `materiais.py pintar` grava, em `$MAT_TRABALHO/final/catarina-esteves`.
```
ANIM=personagens/catarina-esteves/animacao.py
python3 $ANIM base $TRAB
python3 $ANIM resolver $TRAB
python3 $ANIM medir $TRAB
python3 $ANIM bracos $TRAB
python3 $ANIM exportar $TRAB $MAPAS personagens/catarina-esteves
python3 $ANIM gifs personagens/catarina-esteves /caminho/absoluto/tmp
python3 $ANIM imagens personagens/catarina-esteves /caminho/absoluto/tmp
```
Não rode `casca` nela: o recuo do avesso piorou a saia parada. As prévias estão em `animacoes/` (as com `_alto` são vistas a 52°) e as poses-chave das duas versões em `rig_teste.png`.
