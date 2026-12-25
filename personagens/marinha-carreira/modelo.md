# Marinha Carreira, "a Poeira" (a Corredeira): modelo

Mulher de 25 anos, leva recados, 1,58 m, magra: capinha ferrugem com bico à frente e duas pontas que voam atrás, canudo de cana atravessado nas costas, faca de mato na direita. O corpo e a roupa estão em
`pecas.py`; a capinha, o canudo, a correia e a trança em `capinha.py`; as poses de prova em `pose.py`; canudo, correia e faca vêm de `props.py`. O resto vem de `../camponeses/comum/`, sem
alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/marinha-carreira/modelo.py          # cheia, leve, imagens, medidas e tamanho de jogo (10 a 40 min)
... modelo.py cheia | leve                              # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                      # refaz as imagens sem exportar
... modelo.py jogo                                      # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 246 (limite 18 000) | 10 195 | 2048, 64% ocupado | 0,74 px/mm | 52 + 11 | 4, soma 1,0 |
| Leve | 4 617 (limite 5 000) | 3 394 | 512, 64% ocupado | 0,19 px/mm | 52 + 11 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: 463 kB sem ações; sobram cerca de 740 kB até 1,2 MB para as sete. UV: 67 texels repetidos na cheia, 14 na leve.
`_mixamo.fbx`: só os 52 ossos. Altura 1,586 m com o cabelo.

**Silhueta à câmera do jogo (42°) e 64 px** (`tamanho_jogo.png`, cor, cinza e contorno; da esquerda para a direita: parada cheia, parada leve, a correr, Maria, Guiomar, Martim). A correr lê-se como a rápida nas três vistas:
de lado, seta deitada com perna e duas pontas para trás; de costas, pontas abertas em V; de frente, saem o canudo e uma ponta por cima do ombro. **Parada, de frente, o que a separa é o ombro largo da capinha, o canudo e as pernas à vista:** é a vista mais fraca.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 3 921 |
| cabelo e trança | `cabelo`, `cabelo_solto`, `sobrancelha` | calota riscada ao meio, madeixas nas têmporas | `Head` | 819 |
|  | `tranca`, `tranca_fio` | três madeixas cruzadas (na leve, tubo ondulado); passa por cima do canudo | `Head`, `sec_tranca_1`, `2` | 1 178 |
| sapatos | `sapato_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 794 |
| calça | `calca_*`, `atadura_*` | tubo com rugas na canela, volta atada no tornozelo | `Hips`, `UpLeg`, `Leg` | 1 420 |
| camisa | `manga_*`, `cordao_*`, `gola` | manga larga atada no punho, mais fina debaixo da capinha; gola com fundo de 45 por dentro | `Arm`, `ForeArm`, tronco | 1 728 |
| saia com corpo | `saia_corpo`, `saia_cintura`, `cinta` | casca do tronco, franzido, cinto de pano com nó e pontas | tronco | 2 117 |
|  | `saia`, `saia_avesso` | grade de dez pregas que nascem no cinto; avesso junto à barra | `Hips`, `UpLeg`, `sec_saia_*` | 1 920 |
| capinha | `capinha`, `capinha_beira`, `capinha_avesso`, `capinha_nos`, `alfinete` | grade polar pousada nos ombros com os braços caídos e levada à T-pose; bico, V atrás, duas pontas com nó | `Spine2`, `Shoulder`, `Arm`, `sec_ponta_*` | 1 996 |
| canudo | `canudo`, `correia` | Props; a correia assenta na capinha e afunda-a | `Spine2` | 612 |
| faca de mato | `faca` | Props | `sec_arma` | 309 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 432 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`; as `__avesso` são os versos. **Cores e relevo do atlas são provisórios.**

## Variações: tingir por máscara
`marinha-carreira_mascara.png` (2048) e `marinha-carreira_leve_mascara.png` (512) seguem o UV de cada versão:

| Cor na máscara | Tom do design | O que cobre |
|---|---|---|
| vermelho | `tom_capinha` | capinha, avesso, beira, nós |
| verde | `tom_saia` | saia, corpete, cinto |
| azul | `tom_cabelo` | cabelo, trança, sobrancelha |
| branco (os três) | `tom_fio` | fio da ponta da trança |
| preto | nenhum | o resto não se tinge |

Cada ilha só tem uma peça, com sangria de 4 px (2 na leve) para fora. **Leia as máscaras como dados lineares e teste primeiro o branco.** Não juntei cada tom num retângulo único, como diz o design: são várias ilhas por tom, e por isso há máscara.
Os `.glb` não trazem a máscara lá dentro.

## Para o Animador
As poses estão em `pose.POSES`; todas se podem chamar com `c.pecas` montado.
- **Faca:** `pose.faca(ps, palma_mm, direção)` leva a palma direita ao cabo e fecha os dedos. `sec_arma`: origem no meio do cabo, +Z para a ponta, a 270. **Polegar sempre do lado da lâmina.** `pose.larga` tira-a da mão.
- **Esquerda na correia:** `pose.na_correia(ps, r)`. O ponto é (52, -172, 1175) na T-pose e **anda com `Spine2`**: refaça-o em cada quadro.
- **Ombro:** `pose.alivia` passa para o antebraço o que o braço rodar sobre si além de 38°. Sem isso a capinha torce no ombro.
- **Posições provadas** (mm; palma direita, direção da lâmina):

  | Ação, quadro | Palma direita | Direção | Corpo |
  |---|---|---|---|
  | parada | (-300, -180, 830) | (0,10; -0,95; -0,30) | tronco 10° à frente; tornozelo esquerdo 120 adiantado |
  | `walk-loop`, contato | (-300, -200, 850) | (0,05; -0,95; -0,30) | tronco 8°; roda 6° à direita |
  | `run-loop`, contato do pé esquerdo | (-315, -300, 960) | (0,10; -0,80; -0,55) | tronco 18°; bacia baixa 40 |
  | `run-loop`, no ar | (-330, -260, 960) | (0,10; -0,80; -0,55) | bacia sobe 14 |
  | `run-loop`, meio do apoio | (-330, -80, 900) | (0,06; -0,90; -0,42) | bacia baixa 50 |
  | `attack`, 7 | (-360, -20, 765) | (-0,45; -0,45; -0,77) | bacia baixa 80; bacia 10° + tronco 16° à direita |
  | `attack`, 13 | (-130, -780, 1200) | (0,5; -0,8; 0,33) | bacia 120 à frente; bacia 10° + tronco 18° à esquerda; a esquerda larga a correia |
  | `attack`, 17 | (200, -560, 1330) | (0,82; 0,10; 0,56) | bacia 18° + tronco 30° à esquerda |
  | `hit` | (-290, -250, 800) | (0,10; -0,86; -0,45) | dobra 16° para a direita; pés no ar, 60 atrás |
  | `alert`, 13 | (-350, 20, 700) | (-0,40; -0,30; -0,86) | bacia baixa 205, tronco 50°; palma esquerda (150, -430, 500) |
  | `death`, 21 a 25 | faca no chão (-440, -760, 16) | (-0,35; -0,93; 0) | dois joelhos no chão |
  | `death`, repouso | faca no chão (-470, -980, 16) | (-0,35; -0,93; 0) | peito no chão, lado direito da anca em baixo |

- **Pontas da capinha,** graus acima do prumo (metade de cima; de baixo), esquerda e direita. `pose.pontas` sobe-as sozinho se tocarem na saia:

  | Pose | Esquerda | Direita |
  |---|---|---|
  | parada | 9; 9 | 5; 5 |
  | passo | 14; 10 | 8; 4 |
  | corrida: contato, no ar, apoio | 58; 64 · 48; 38 · 52; 52 | 46; 36 · 50; 50 · 52; 52 |
  | `attack` 7, 13, 17 | 10; 10 · 24; 16 · 30; 26 | 4; 14 · 34; 30 · 18; 8 |
  | `hit` | 10; 10 | 22; 22 |
  | `alert`, 13 | 46; 34 | 34; 28 |

- **A correr, abra-as 24° para fora** (`abre=24`): é o que as mostra de frente e de costas. **A direita não passa de 50°:** a raiz dela sai debaixo do canudo, e a 60° entrava 17 nele.
- **Trança:** `pose.tranca` faz passar por cima do canudo e da capinha. A correr, `sec_tranca_2` vai 20 a 32° para trás e balança ±12° de lado.
- **`sec_saia_*`:** de pé, `comum/pose.soltar_saia` (já dentro de `pose.fim`). Com a coxa a mais de 40°, `pose.no_colo(ps, desce)`: `FE` e `FD` copiam giro **e posição** das coxas, `F` a média.
- **Cotovelo direito a correr:** provado entre x -262 e -327 (o design pede 270; no apoio faltam 8); a manga nunca chega a menos de 86 do canudo.

## Poses testadas (mm; cheia, e leve entre parênteses quando muda)
Menor folga e, quando fura, quantos pontos. Perna × saia (pele) nunca fura de pé.

| Pose | Calça × saia | Pontas × saia | Pontas ao canudo | Trança × capinha | Trança × canudo | Canudo × capinha | Lâmina ao corpo | Altura | À frente / atrás |
|---|---|---|---|---|---|---|---|---:|---:|
| parada | 4 (6) | 5 (4) | 77 (93) | -3, 2 de 142 (6) | 1 | 6 (8) | 108 | 1565 | 431 / 249 |
| passo (`walk-loop`) | 4 (8) | 18 (21) | 71 (78) | -7, 4 de 146 (4) | 3 (2) | 6 (7) | 107 | 1557 | 459 / 340 |
| corrida (`run-loop`, contato) | 3 (7) | longe | 26 | -12, 15 de 151 (-2, 1 de 12) | 4 | 5 (-3, 2 de 12) | 100 | 1529 | 522 / 517 |
| voo (`run-loop`, no ar) | 2 (4) | longe | 21 (20) | -14, 13 de 149 (-2, 1 de 13) | 3 (2) | 3 (-7, 3 de 14) | 104 (103) | 1583 | 508 / 555 |
| apoio (`run-loop`, meio do apoio) | 3 (8) | longe | 20 (22) | -11, 5 de 142 (-1, 1 de 13) | 1 | 5 (-2, 2 de 15) | 112 | 1520 | 318 / 520 |
| arma (`attack`, 7) | 4 (3) | 7 (4) | 90 (105) | -13, 14 de 153 (-5, 1 de 13) | 6 (1) | 6 (10) | 109 | 1485 | 341 / 263 |
| golpe (`attack`, 13) | 4 (5) | longe | 65 (72) | -14, 10 de 137 (-4, 1 de 13) | 1 | 6 | 109 (108) | 1494 | 1006 / 191 |
| segue (`attack`, 17) | 5 (7) | 27 (48) | 68 (74) | -8, 5 de 140 (1) | 1 | 6 | 107 (106) | 1520 | 633 / 287 |
| dano (`hit`) | 4 (7) | 5 (12) | 58 (63) | -6, 4 de 146 (6) | 3 | 6 (4) | 112 | 1499 | 480 / 404 |
| alerta (`alert`, 13) | 1 (10) | 26 (44) | 84 (94) | -25, 50 de 153 (-16, 2 de 13) | 12 (2) | 6 (9) | 114 | 1241 | 504 / 407 |
| cabeça 40° à esquerda, 25° para baixo | 4 (6) | 5 (4) | 77 (93) | 11 (21) | 8 (13) | 6 (8) | 108 | 1538 | 431 / 230 |
| cabeça 40° à direita, 25° para baixo | 4 (6) | 5 (4) | 77 (93) | 20 (27) | 1 | 6 (8) | 108 | 1538 | 431 / 276 |
| braços erguidos (prova) | 3 (11) | 4 | 63 (78) | 4 (12) | 9 (12) | 6 | 74 (77) | 1768 | 396 / 209 |
| ajoelhada (`death`, 21 a 25) | -42, 45 de 248 (-27, 10 de 63) | 9 (35) | 109 (119) | -12, 16 de 147 (-4, 2 de 13) | 3 (2) | 7 (13) | 476 | 776 | 1020 / 484 |
| deitada (`death`, repouso) | -24, 35 de 223 (-9, 7 de 59) | -12, 4 de 36 (-7, 1 de 6) | 54 (65) | 2 (8) | longe | 6 (3) | 362 (363) | 411 | 1240 / 746 |

Parada: 647 de largo, barra a z 404, solas a 0. "Longe": nada a menos do alcance da medida. A corrida fica abaixo dos 600 à frente que o design permite.

## Ossos extras
| Osso | Pai | Origem (mm) |
|---|---|---|
| `sec_arma` | `RightHand` | na palma |
| `sec_ponta_E1` → `E2` | `Spine2` | (90, 78, 1060) → (92, 118, 800) |
| `sec_ponta_D1` → `D2` | `Spine2` | (-85, 74, 985) → (-90, 112, 765) |
| `sec_tranca_1` → `2` | `Head` | (0, 58, 1345) → (0, 165, 1130) |
| `sec_saia_FE`, `FD` | `Hips` | (±92, -130), na cintura |
| `sec_saia_F`, `T` | `Hips` | (0, -145) e (0, 100), na cintura |

Na T-pose a faca aponta para a frente (-Y). No `_mixamo.fbx` ela vai com `RightHand`, as pontas com `Spine2`, a trança com `Head` e a saia com `Hips` e `UpLeg`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `marinha-carreira_mixamo.fbx`. As ações voltam sem pontas, trança nem saia animadas: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `marinha-carreira.glb` ou `_leve.glb` (longe, muitas em cena).

## Desvios do design
- **Canudo 50 mais perto das costas** (y 137 em baixo e 135 em cima, e não 185; na leve, 148 e 150): a 185 ficava no ar.
- **Ponta direita da capinha:** sai por baixo do canudo e só fica livre dali para baixo. Por isso o osso dela nasce 75 mais abaixo que o da esquerda.
- **Faca a correr com a ponta para a frente e para baixo,** e não para trás. É a pega da parada e do `attack`; para trás, a mão teria de trocar de pega.
- **`death`:** provada com os dois joelhos no chão, e não só o direito. No repouso tem 411 de alto (424 na leve), e não até 350: é a anca de lado com a saia.
- **Rosto:** `pecas.ALVOS` abre um pouco os olhos, enche os lábios e arredonda a cabeça. Com os alvos do design saía de cara dura.
- **`sec_saia_T`** a y 100: é onde o pano cai.
- **Triângulos:** 17 246, e não os 12 250 previstos no design; está dentro do limite da encomenda.
- **Câmera:** as provas são a 42°, como manda a encomenda; o design ainda fala em 52°.

## Limites conhecidos
- **Ajoelhada:** a calça entra na saia até 42 em 45 pontos, e a palma esquerda fica 40 acima do chão previsto. É pose de passagem.
- **Deitada:** a calça entra na saia 24 em 35 pontos, as pontas 12 em 4, e a barra passa 62 abaixo do chão, que a tapa. Assente os painéis ao animar.
- **Raiz da trança:** entra na capinha junto à nuca, até 14 na corrida e no `attack` e 25 no `alert`. É por baixo do cabelo e não se vê buraco.
- **Leve, a correr:** a ponta direita toca no canudo, até 7 em 3 pontos.
- **`alert`:** a saia abre muito do lado esquerdo e, de costas, faz uma aba; suavize `sec_saia_FE` e `F`.
- **Capinha sobre o braço:** 1 a 3 pontos da manga entram até 8 na beira. Na leve, um bico pequeno do cotovelo esquerdo vê-se de perto.
- **Leve de perto:** rosto e cabelo facetados. É para longe; de perto, use a cheia.
- **T-pose:** a beira da capinha sai poligonal nos ombros. Só se vê com os braços abertos.

## Dúvidas para o Designer
1. Na corrida, a faca fica com a ponta para a frente e para baixo, ou quer mesmo para trás? Para trás precisa de uma troca de pega à entrada e à saída do ciclo.
2. O repouso da `death` pode ficar com 411 de alto, ou prefere as ancas mais de bruços para descer a 350?
