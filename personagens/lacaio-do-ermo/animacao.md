# Lacaio do Ermo: animação

Sete ações a 30 fps, iguais no `.glb` e no `.fbx`, na versão cheia e na leve (58 ossos). Descanso em T-pose, sem osso em escala.
O tempo do quadro q é (q − 1) / 30 s.

| Ação | Quadros | Segundos | Loop | Velocidade | Eventos (quadro) |
|---|---|---|---|---|---|
| `idle-loop` | 121 | 4,00 | sim | 0 | ferramenta apoiada; não respira, a capa se mexe devagar |
| `walk-loop` | 33 | 1,07 | sim | **0,78 m/s** | pé E apoia no 17, pé D no 1; no lugar |
| `run-loop` | 21 | 0,67 | sim | **2,40 m/s** | pé D apoia no 1, pé E no 11; no lugar |
| `attack` | 60 | 1,97 | não | 0 (pé D avança 31 cm e volta) | arma 1–15; golpe 16–23; **acerto no 20 = 0,63 s**; pé D planta no 18; volta ao parado 31–60 |
| `hit` | 28 | 0,90 | não | 0 (pé D recua 15 cm e volta) | encolhe até o 5; pé planta no 7 |
| `death` | 86 | 2,83 | não, segure o fim | 0 | mãos soltam 3–9; bacia bate ~19; crânio pousa ~36; capa pousa 34–50; tudo parado no 73; **apagar o risco 44 → 72** |
| `spawn` | 90 | 2,97 | não | 0 | 1–38 só o alto do crânio; **acender o risco 13 → 18**; rompe a terra 40–47; mão E crava o cabo ~50; pés plantam 60 e 63; giro de ombros 66–83 |

- `attack`, `hit` e `spawn` acabam no quadro 1 do `idle-loop`, em posição e velocidade: emende sem mistura. Para cancelar no meio, misture 0,12 a 0,20 s.
- `spawn` toca junto do `summon` do Venâncio, quadro a quadro (campainha 13, chamado 39, puxões 48 e 62, fim 90).
- No `spawn`, o que ainda não nasceu está abaixo de z 0: o jogo precisa de um piso opaco.
- O risco aceso é a textura de emissão. O arquivo não a anima: o jogo muda a força da emissão nos quadros da tabela.

## Medidas (todos os quadros, mm, cheia / leve)

| Ação | Pé patina | Mão ao cabo | Vão de junta | Braço a capa | Costelas a capa | Linho a capa | Cabo ou lâmina a pernas | Cabo ou lâmina a capa |
|---|---|---|---|---|---|---|---|---|
| `idle-loop` | 0,0 / 0,0 | 0,1 / 0,7 | 1,2 / 1,8 | 22,6 / longe | 18,3 / 18,0 | 13,0 / 17,2 | 65,8 / 77,3 | 17,0 / 13,3 |
| `attack` | 0,4 / 0,2 | 1,5 / 1,1 | 1,3 / 2,7 | 13,6 / 18,5 | 18,3 / 17,3 | 11,0 / 15,3 | 7,8 / 12,5 | 20,0 / 16,6 |
| `spawn` (52–90) | 0,0 / 0,0 | 0,5 / 0,8 | 1,2 / 2,8 | 14,2 / 35,0 | 17,3 / 16,6 | 12,3 / 15,2 | 48,2 / 50,8 | 12,2 / 16,5 |
| `walk-loop` | 0,5 / 0,2 | 0,2 / 0,6 | 1,2 / 1,9 | 21,9 / 81,1 | 18,3 / 17,6 | 17,4 / 21,1 | longe / longe | longe / longe |
| `run-loop` | 0,8 / 0,0 | 0,2 / 0,7 | 1,2 / 1,8 | 20,0 / 83,7 | 18,3 / 17,3 | 14,4 / 20,9 | 22,6 / 26,8 | longe / longe |
| `hit` | 0,1 / 0,0 | 0,3 / 0,7 | 1,2 / 1,8 | 8,3 / 5,8 | 18,3 / 17,4 | 14,2 / 17,0 | 11,2 / 6,4 | 15,3 / 14,0 |

Emendas: loops fecham com 0,00 mm e 0,03°; começo e fim de `attack`, `hit` e fim de `spawn` diferem do parado em 0,00 mm e 0,03°.
Chão: ossos e ferramenta não entram no piso, menos a sola do cabo da leve (1,5 mm no parado) e a ponta do linho na `death` (1,4 mm no quadro 23).

A patela da cheia fica fora da coluna "Vão de junta": é uma ilha solta, presa à canela. Recuada 10 mm, o pior vão é 0,0 no `idle-loop`, 2,3 no
`attack`, 3,1 no `hit`, 4,0 no `walk-loop`, 4,2 no `run-loop` e no `spawn`; na `death` os ossos se separam de propósito.

A `leve` passa de 1,5 mm de vão em dois pontos: punho direito dobrado (2,7 no `attack` 18, 2,8 no `spawn` 63) e polegar direito
(1,8 a 1,9). Na `attack`, o antebraço passa a 1,7 mm das costelas (quadro 33) e a 5,9 da bacia (28), sem tocar.

Cruzamentos conhecidos, em mm:
- `spawn` 44–51, ao romper a terra: crânio e gola 12, crânio e linho 11, braços e capa 5.
- `death` 21–32: a bacia toca a capa no 21–23 (6), braço e mão no 22–23 (5), e o crânio, maior que o furo da gola, cruza a borda ao descer, no 25–32 (12). Do 33 em diante nada cruza a capa; dentro do monte, coberto, os ossos se cruzam até 12.

## Ossos extras

| Osso | Pai | Movimento gravado |
|---|---|---|
| `sec_capa` | `mixamorig:Spine2` | rígido; no `spawn` atrasa 4 quadros no giro de ombros; na `death` se solta no 23 e cai sozinho |
| `sec_capa_E`, `sec_capa_D` | `sec_capa` | copiam o braço, sem a torção |
| `sec_capa_T` | `sec_capa` | mola: costas, abre ao correr |
| `sec_linho` | `sec_capa` | mola: pontas do linho |
| `sec_arma` | `mixamorig:RightHand` | a mão corre pelo cabo; na `death` a ferramenta cai solta |

O balanço já está gravado e a engine não precisa de física. Mola por cima serve só para `sec_capa_T` e `sec_linho`, com valores de
partida não testados numa engine; desligue-a em `death` e `spawn`. Nunca ponha mola nos painéis E e D: eles seguem o braço.

| Osso | Godot `SpringBoneSimulator3D` (rigidez / arrasto / gravidade / raio) | Unity Dynamic Bone (damping / elasticity / stiffness / inert) |
|---|---|---|
| `sec_capa_T` | 1,6 / 0,5 / 0,3 / 0,02 | 0,3 / 0,1 / 0,6 / 0,4 |
| `sec_linho` | 0,8 / 0,4 / 0,6 / 0,015 | 0,2 / 0,1 / 0,4 / 0,3 |

No Unity com Magica Cloth 2: um *BoneCloth* por osso, *Gravity* 0,3 e *Damping* 0,5.

## Tocar
`death` e `spawn` movem ossos por translação. Ferramentas de redirecionamento jogam isso fora: siga as notas abaixo.

- **Godot 4**: use o `.glb`; o sufixo `-loop` liga o loop sozinho. Não redirecione. Se usar BoneMap, desligue em *Remove Tracks* as
  opções *Unimportant Positions* e *Unmapped Bones*. `anim.play("attack", 0.1)` e depois `anim.queue("idle-loop")`.
- **Unity**: use o `.fbx` com *Rig = Generic* para estas sete ações. Em Humanoid, `death` e `spawn` perdem a queda dos ossos, e os
  `sec_*` só tocam se marcados em *Animation > Mask*. Marque *Loop Time* nos três `-loop`.
- **three.js**: `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "attack")).play()`. Em `death`, `setLoop(THREE.LoopOnce)`
  e `clampWhenFinished = true`. Com sombra ligada, use `light.shadow.bias = -0.002`: no valor padrão, a faixa da capa da leve logo abaixo da
  camada de cima fica quase preta de perto.
- **Blender**: o importador de FBX liga ossos encostados (*Connected*), e osso ligado não se desloca: a `death` sai errada só ali.
  Use o `.glb` ou desmarque *Connected* nos ossos.
- `walk-loop` e `run-loop` não movem a raiz: mova o personagem na velocidade da tabela. Noutra velocidade, mude a velocidade do clipe na mesma proporção.

## Mixamo
`lacaio-do-ermo_mixamo.fbx` tem só os 52 ossos padrão, em T-pose e sem ações. O que se perde: a capa inteira fica rígida com `Spine2`
(não acompanha os braços, e animação com braço alto fura a capa), o linho não balança, e a roçadoura fica presa à mão direita.
As ações daqui não dependem dele.

## Refazer
`TRAB` é uma pasta fora do repositório com `lacaio_final.blend` e `lacaio_final_leve.blend`; `MAPAS` tem `mapas_cheia/` e `mapas_leve/`.

```
python3 animacao.py resolver TRAB [ação ...]     # calcula os movimentos
python3 animacao.py medir TRAB                   # régua em todos os quadros, nas duas versões
python3 animacao.py exportar TRAB MAPAS .        # os quatro arquivos e o _mixamo.fbx
python3 animacao.py gifs . TMP [ação ...]        # animacoes/*.gif, a partir do .glb final
python3 animacao.py imagens . TMP                # preview.png e rig_teste.png, a partir do .glb final
```
Depois de `materiais.py trocar`, rode `imagens` e `gifs`: os dois leem o `.glb` já trocado. Não é preciso exportar de novo.
O `modelo.py` regrava os modelos sem textura e sem ações.

## Ações novas (em separado)
`attack_2`, `attack_wide`, `carry-loop` e `death_elite` estão em `acoes/lacaio_acoes.glb` (320 KB): o mesmo esqueleto de 58 ossos, sem malha. Os `.glb` e `.fbx`
prontos continuam só com as sete ações de antes. 30 qps, no lugar; tempo do quadro q = (q - 1) / 30. Coordenadas em mm, com o lacaio de frente para
-Y e a esquerda dele em +X; no glTF (Godot, three.js), a frente é +Z e a altura é Y.

| Ação | Quadros | Segundos | Loop | Acerto | Janela de dano | Cancelável |
|---|---|---|---|---|---|---|
| `attack_2` | 37 | 1,20 | não | 13 (0,40 s) | 12–15 | do 20 |
| `attack_wide` | 43 | 1,40 | não | 17–18 (0,55 s) | 13–23 | do 28 |
| `carry-loop` | 91 | 3,00 | sim | | | |
| `death_elite` (**só para o elite**) | 86 | 2,83 | não, segure o fim | | | |

Prévias: `animacoes/<ação>.gif` (45°) e `<ação>_alto.gif` (52°). Os dois golpes começam e acabam no quadro 1 do `idle-loop`.

### Onde a lâmina passa
Meio do fio / ponta da ferramenta: distância à frente da origem e altura.

| | Comum | Elite (1810) |
|---|---|---|
| `attack_2` 13, acerto | 1530 × 1225 / 1680 × 1210 | 1645 × 1260 / 1860 × 1225 |
| `attack_2` 16–17, fim do corte | 1510 × 850 / 1650 × 800 | 1630 × 860 / 1825 × 770 |
| `attack_wide` 17–18, em frente | 1335 × 1465 / 1450 × 1545 | 1420 × 1520 / 1590 × 1640 |

- **`attack_2`**: corte de cima, alvo a 1,2–1,6 m. A pose forte é no 7–8, com a lâmina atrás e acima do ombro direito (fio a ~2000 de altura). Passa na
  altura do pescoço no 12 (1485), no peito de quem tem 1,80 m no 13 e para na cintura no 16, 225 à esquerda dele. O pé esquerdo avança 200 e planta com o
  golpe. No acerto a lâmina começa a 1,3 m da origem: num alvo a 1,0 m quem encosta é o cabo, então conte cabo e lâmina no dano.
- **`attack_wide`**: alvo a 1,2–1,5 m, da esquerda para a direita dele. O cabo gira 209°. Contado da origem, o fio vai de 65° à esquerda (quadro 13) a 75°
  à direita (23), a mais de 6 m/s; por isso a janela é 13–23.
  Passa pela frente na linha do ombro (1465 a 1545) e sobe a 1650–1735 nas pontas, acima do crânio de outro lacaio parado (~1550).

### `carry-loop`: onde pôr a pedra
| Na origem do lacaio, escala 1,00 | Valor |
|---|---|
| Plano de baixo da pedra | altura **1300**, horizontal, parado em todos os quadros (o apoio varia até 0,8 mm) |
| Borda da frente | y **-170** (170 à frente da origem); a pedra segue para trás |
| Contato | y -133 a -53, atrás da gola; a capa afunda até 8 na cheia e 5 na leve |
| Crânio | y -394 a -227, topo a 1415: fica à frente da borda, com o risco à vista |

A bacia passa 24 mm de um lado para o outro por baixo da pedra. A roçadoura fica deitada no chão, entre os pés, com a lâmina para a frente.
Entre no loop com mistura de 0,35 s. A ferramenta vai das mãos ao chão nesse tempo: esconda a troca com a poeira da pedra.

### `death_elite`: só para o elite
É a `death` aprovada, osso por osso; só a capa, o linho e a ferramenta caem de outro jeito. Toque-a na malha `elite`; `comum`, `rala` e `remendada`
continuam com a `death`. Está também nos arquivos `lacaio-do-ermo_variantes*`. Prova, ao lado da `comum`: `animacoes/death_elite_folha.png`.

| Baque | Quadro | Segundo |
|---|---|---|
| Cabo e lâmina no chão | ~17 | 0,53 |
| Bacia | 19 | 0,60 |
| Crânio | 36 | 1,17 |
| Ponta esquerda da asa no chão | 38 | 1,23 |
| Ponta direita dobra sobre o monte | 47 | 1,53 |
| A direita sobe um palmo e volta a encostar | 57 | 1,87 |
| Capa parada / tudo parado | 66 / 73 | 2,17 / 2,40 |
| **Apagar o risco** | 44 → 72 | 1,43 → 2,37 |

- No fim, a beira esquerda da asa fica a 2 mm do chão (na `death`, a 177) e a direita encosta nos ossos, a 93 de altura (antes 210).
- A lâmina deita rente ao chão: 0 no fim e 1,7 para dentro no pior quadro, o 8, que é o apoio da `death` (antes 20).
- A palha de baixo cede, coberta pela asa: até 68 abaixo do piso no lado esquerdo e ~140 dentro do monte. Num piso transparente ou vazado, isso aparece.
- No baque, só no 38, a asa raspa 25 no pé caído. Parada, as franjas de baixo cruzam a testa do crânio.

### Medidas (todos os quadros, mm, cheia / leve)
| | `attack_2` | `attack_wide` | `carry-loop` |
|---|---|---|---|
| Pé de apoio escorrega | 0,1 / 0,1 | 0,1 / 0,1 | 0 / 0 |
| Mão ao cabo | 1,2 / 1,3 | 0,9 / 0,9 | não segura |
| Vão entre ossos | 1,3 / 2,7 | 1,4 / 2,8 | 1,1 / 1,1 |
| Braço à capa | 14 / 20 | 13 / 36 | 23 / 79 |
| Ferramenta à capa | 16 / 14 | 14 / 11 | |
| Ferramenta à capa, roçadoura do elite | 8 / 7 | 8 / 1,6 | |
| Ferramenta às pernas | 18 / 18 | 48 / 45 | 190 / 193 |
| Antebraço às costelas; à bacia | 11; 7 | 6; 8 | 36; 39 |
| Abaixo do chão | 0 / 1,5 | 0 / 1,5 | 0 / 0 |

- Juntas, no máximo: cotovelo 101°, punho 40° (a pose do parado), torção do antebraço 37°, joelho 67° nos golpes e 48° no `carry-loop`.
- Com a roçadoura do elite (`props/rocadoura_elite*.glb`), os 7 a 8 são do quadro 1, a pose do parado; o 1,6 é só no quadro 2 do `attack_wide`, na leve.
- No `carry-loop` da leve, a ponta do dedo médio direito entra 2,9 no fêmur em que se apoia; não se vê na câmera do jogo.
- **Falta medir com as malhas novas** (rala, remendada e a capa do elite, com asa): aqui só há a capa comum.

### O que difere do desenho
- `attack_2`: no acerto o cabo está a 24° acima da horizontal e acaba a 11°. A mão de trás corre até 130 da ponta do cabo, o que afasta o cabo das pernas.
  Na armação, a mão direita passa do ombro (1490 contra 1265) e a esquerda fica na altura dele.
- `attack_wide`: as mãos correm até 130 e 470 da ponta do cabo, para dar alcance sem esticar o braço (cotovelos a 41° e 68° no acerto).

### Juntar e refazer
```
python3 acoes_novas.py anexar BASE.glb SAIDA.glb   # cola as quatro ações num .glb com este esqueleto; o resto não muda
python3 acoes_novas.py resolver TRAB [ação ...]    # calcula as poses
python3 acoes_novas.py medir TRAB [ação ...]       # régua: cheia e leve, com a roçadoura comum e a do elite
python3 acoes_novas.py tabela TRAB ação [elite]    # posição da lâmina quadro a quadro
python3 acoes_novas.py exportar TRAB               # acoes/lacaio_acoes.glb
node acoes/previa.js gif acoes/lacaio_acoes.glb animacoes attack_2 fim=37 com=alvo dist=1.3 alt=3.7   # GIFs; opções no topo do arquivo
```
`TRAB` é uma pasta vazia qualquer: tudo parte dos `.glb` prontos, sem Blender. Para o `.fbx`, importe o `.glb` já juntado no Blender e exporte.
Na web e no Godot, as ações também tocam direto deste arquivo sobre qualquer malha com este esqueleto, pelos nomes dos ossos.
