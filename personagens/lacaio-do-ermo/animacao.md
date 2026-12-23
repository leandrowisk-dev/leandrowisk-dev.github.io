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
