# Senhorinha Fagundes, "a Três-Vidas": modelo

Caseira larga de 60 anos: lenço de ombros cor de palha em triângulo, saia azul em sino, touca branca e a aguilhada a prumo nas duas mãos. O corpo, o vestido, a touca e a
colocação dos props estão em `pecas.py`; o lenço em `lenco.py`; as poses de prova em `pose.py`; vara e bolsa vêm de `props.py`. O resto vem de `../camponeses/comum/`, sem
alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/senhorinha-fagundes/modelo.py            # cheia, leve, imagens, medidas e tamanho de jogo (~35 min)
... modelo.py cheia | leve                                   # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                           # refaz as imagens sem exportar
... modelo.py jogo                                           # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 16 694 (limite 18 000) | 10 379 | 2048, 56% ocupado | 0,66 px/mm | 52 + 8 | 4, soma 1,0 |
| Leve | 4 972 (limite 5 000) | 3 289 | 512, 55% ocupado | 0,18 px/mm | 52 + 8 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: ~440 kB. UV: 68 texels repetidos na cheia, 15 na leve. `_mixamo.fbx`: só os 52 ossos. Altura 1,70 m.

**Silhueta a 52° e 64 px: passa, em cor e em cinza.** Ombros e touca claros sobre um sino escuro. A Guiomar é o contrário: sino e tronco no mesmo tom, com o disco claro em
baixo. A Maria tem o claro no avental e a pá em diagonal. O Egas é um bloco inteiro com arco. Ver `tamanho_jogo.png`.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 4 012 |
| cabelo | `cabelo`, `sobrancelha` | faixa à mostra na testa e nas têmporas | `Head` | 176 |
| touca | `touca`, `touca_barra`, `touca_fita` | casca da cabeça, orelhas por dentro | `Head`, `Neck` | 1 132 |
| vestido, gola | `vestido_corpo`, `vestido_cintura`, `manga_*`, `rolo_*`, `gola` | casca do tronco e do braço, costuradas vértice a vértice; franzido até o cinto | tronco, `Arm`, `ForeArm` | 2 168 |
|  | `vestido_saia`, `saia_avesso` | grade de doze pregas, avesso escuro na barra | `Hips`, `UpLeg`, `sec_saia_*` | 2 280 |
| lenço | `lenco`, `lenco_beira`, `lenco_avesso` | pano de duas folhas, desenhado na pose parada | `Spine1/2`, `Shoulder`, `Arm`, `sec_lenco_T` | 3 554 |
| cinto | `cinto` | tira de 42 com nó e duas pontas, por cima das pontas do lenço | cintura, `sec_saia_*` nas pontas | 480 |
| tamancos | `sapato_*`, `meia_*` | casca do pé, sola de pau | `Leg`, `Foot`, `ToeBase` | 804 |
| bolsa do contrato | `bolsa` | Props, assente no peito | os do vestido | 300 |
| aguilhada | `aguilhada` | Props | `sec_arma` | 1 298 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 490 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cores e relevo do atlas são provisórios. Lista, beira virada, dobras
e terra da barra já estão no sítio certo.

## Como o lenço foi feito
1. É traçado **na pose parada**, por cima do vestido, e vai à T-pose pelo inverso da mistura dos ossos. **Na T-pose abre-se em balão: é esperado.**
2. As pontas da frente acabam atrás do cinto e não saem de lá em nenhuma pose. A beira do V vai com o peito, não com o braço.
3. O vestido debaixo do lenço foi **cortado** (menos 55 mm a contar das beiras) e afinado: o que não existe não fura o pano. Não ligue o vestido inteiro por baixo.
4. Peito, franzido e mangas partilham a costura, com a mesma cor e as mesmas normais: não há risco nas emendas.

## Para o Animador
A regra completa está em `pose.fim` e pode ser chamada quadro a quadro, com `c.pecas` montado: saia primeiro, depois a ponta do lenço.
- **Vara:** `pose.vara(ps, matriz, s_dir, s_esq)` leva as palmas às pegas do eixo torto e fecha os dedos. Pegas: parada 1085 e 1212, golpe 750 e 1250, `alert` e `call_group` 900,
  morte 1250.
- **Vara contra lenço.** Com os pés da vara do design a haste cortava o pano. Use estes, provados nas duas versões, e interpole entre eles:

  | Quadro | Ponteira | Pé da vara | Tronco para a direita |
  |---|---|---|---:|
  | `attack`, 12 | (-100, -640, 1290) | **(-640, 1175, 1080)** | bacia 16 + tronco 30 |
  | `attack`, 19 | (-60, -1000, 1330) | **(-500, 789, 1080)** | bacia 10 + tronco 25 |
  | `call_group`, 24 | (-150, -1280, 1375) | palma direita em **(-245, -330, 1390)** | tronco -4 |
  | `alert`, 13 | (-135, -1133, 1367) | (-320, 587, 2015) | 0 |

- **`attack`:** os pés não se mexem; a bacia avança 90 e desce 30. Os cotovelos ficam a 132° e 104°, longe da extensão.
- **`call_group`, 9:** o indicador e o médio esquerdos ficam com as pontas entre os lábios; o quadro acha a mão a partir da boca (`pose.assobio`).
- **`sec_lenco_T`** pende a prumo e pousa na saia: sai para trás só o que ela empurra (`pose.ponta`).
- **`sec_saia_*`:** `comum/pose.soltar_saia`. `FF` e `TT` são filhos de `F` e `T`.
- **No chão** essa conta não serve: rode à mão, em X. Ajoelhada: `FE`/`FD` -6, `F` -5, `T` 46, `TT` 8, com os calcanhares 14° para dentro. Deitada: `FE`/`FD` 8, `F` 10, `FF` 4, `T` -14,
  `TT` -12.
- **Barra:** nunca toca no chão de pé. O ponto mais baixo é na corrida, a 47.

## Poses testadas (mm; cheia, e leve entre parênteses quando muda)
| Pose | Perna × saia | Vara ao pano | Vara à cabeça | Barra, z |
|---|---:|---:|---:|---:|
| parada | 21 (0 de 48) | 38 (35) | 109 | 80 |
| passo | 19 (0 de 81) | 31 (37) | 221 | 56 (59) |
| corrida | 19 (0 de 80) | 60 (87) | 302 | 49 (47) |
| recolhe (`attack`, 12) | 18 (0 de 80) | **5** | 210 | 51 |
| golpe (`attack`, 19) | 21 (0 de 51) | 13 (11) | 200 | 59 |
| encolhe (`hit`) | 21 (0 de 48) | 38 (35) | 117 | 80 |
| alerta (`alert`, 13) | 21 (0 de 48) | 236 | 200 | 80 |
| assobio (`call_group`, 9) | 21 (0 de 48) | 38 (35) | 115 | 80 |
| chama (`call_group`, 24) | 21 (0 de 48) | 19 (13) | 171 | 80 |
| cabeça 40° à esquerda, 25° para baixo | 21 (0 de 48) | 38 | 137 | 80 |
| cabeça 40° à direita, 25° para baixo | 21 (0 de 48) | 38 | **63** | 80 |
| braços erguidos (prova) | 21 (0 de 49) | 318 | 453 | 92 |
| ajoelhada (`death`, 30) | 19 (0 de 47) | 76 | 184 | no chão |
| sentada (prova) | -33 (21 de 151) | 17 | 381 | no chão |
| deitada (`death`, repouso) | 7 (0 de 184) | 11 | 279 | no chão; ponto mais alto 330 (312) |

Parada: ombros 663, barra 738 × 633, ponta das costas z 826, frente 402. Solas a 0.

## Ossos extras
`sec_arma` (filho de `RightHand`, na palma, +Z para a ponteira), `sec_lenco_T` (filho de `Spine2`, em (0, 100, 1050)), `sec_saia_FE/FD/F/T` (filhos de `Hips`), `FF` e `TT` (filhos de `F` e
`T`). Todos aceitam giro, posição e escala.

Na T-pose a vara está deitada para a frente, na palma. No `_mixamo.fbx` ela vai com `RightHand`, a saia com `Hips` e `UpLeg`, a ponta do lenço com `Spine2`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `senhorinha-fagundes_mixamo.fbx`. As ações voltam sem saia nem ponta do lenço animadas: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `senhorinha-fagundes.glb` ou `_leve.glb` (longe, muitas em cena).

## Desvios do design
- **Ombros do lenço 663**, e não 600: reforça o triângulo a 64 px (o design manda alargar aqui).
- **V mais cheio à volta da bolsa:** a linha direta de 190 em z 1240 até o cinto tapava-lhe o canto de baixo.
- **Alvos do corpo:** com os do design saía uma mulher magra e nova. `pecas.MACROS` e `pecas.ALVOS` põem peso, cintura e rosto de 60 anos.
- **Lenço acompanha o braço quase inteiro** (peso até 0,96): com menos, a manga furava o ombro.
- **Pivô de `sec_lenco_T` em (0, 100, 1050)**, dentro do pano, e não (0, 165, 1040).
- **Vara na T-pose:** `pecas.matriz_vara`, com a ponteira do lado do polegar, e não a matriz de `props.py`.
- **Pé da vara no `attack`, palma direita no `call_group`:** ver Para o Animador.
- **Azul no render:** matiz 216° a 222° e saturação até 0,33 nas costas, contra 208° a 220° e 0,30. À frente e de cima fica dentro.

## Limites conhecidos
- **`attack`, 12:** a vara passa a 5 do lenço, atrás do braço direito. É o ponto mais justo.
- **Braços acima da cabeça:** o lenço enfuna, porque as pontas estão presas no cinto. Nenhuma ação pede isso.
- **Ajoelhada e sentada:** giros fixos; a saia de trás fica aberta para o lado. A `death` tem de a assentar.
- **Sentada:** as pernas saem 33 da saia. É só prova.
- **Leve:** a lista azul tem a beira serrilhada de perto; o rosto é simples; a fita da touca é um fio.
- Vista por baixo ou muito de lado, vê-se o escuro entre a ponta das costas e a saia.

## Dúvidas para o Designer
- O pé da vara no `attack` pode ficar em (-640, 1175, 1080) no 12 e (-500, 789, 1080) no 19?
- No `call_group`, a palma direita pode ficar em (-245, -330, 1390)?
