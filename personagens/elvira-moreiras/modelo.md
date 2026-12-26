# Elvira Moreiras, "a Espreita": modelo

Tecedeira de 42 anos, 1,58 m, ancas largas: anel claro da rodilha na cabeça, avental de tear com duas barras, vassoura de giesta do ombro ao chão. O corpo e a roupa estão em
`pecas.py`; o avental, a fita e o laço em `avental_tear.py`; as poses de prova em `pose.py`; rodilha e vassoura vêm de `props.py`. O resto vem de `../camponeses/comum/`, sem
alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/elvira-moreiras/modelo.py           # cheia, leve, imagens, medidas e tamanho de jogo (~45 min)
... modelo.py cheia | leve                              # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                      # refaz as imagens sem exportar
... modelo.py jogo                                      # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 16 164 (limite 18 000) | 9 964 | 2048, 60% ocupado | 0,62 px/mm | 52 + 8 | 4, soma 1,0 |
| Leve | 4 818 (limite 5 000) | 3 356 | 512, 57% ocupado | 0,16 px/mm | 52 + 8 | 4, soma 1,0 |

Os números são os dos ficheiros com ações. O `modelo.py` sozinho dá 16 344 e 4 874: o `animacao.py exportar` tira da saia 180 e 56 triângulos que o avental tapa a mais de 60 das beiras, recua o resto da saia tapada até 18 e dá ao avental os pesos da saia por baixo. Assim a saia não fura o avental quando ela dobra. O `_mixamo.fbx` não passa por isso e fica com a malha inteira.

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: 443 kB sem ações, 907 kB com as sete. UV: 148 texels repetidos na cheia, 12 na leve. `_mixamo.fbx`: só os 52 ossos.
Corpo 1,58 m; com a rodilha, 1,60 m.

**Silhueta à câmera do jogo (42°) e 64 px:** o anel mede 10 px de largo, com buraco escuro de 5; as barras do avental, 3 e 2 px (contas pela escala). Em `tamanho_jogo.png`, cor e cinza, ao lado da Maria, da Guiomar e da Senhorinha: o anel separa-a nas três vistas, porque as outras têm a cabeça cheia. As barras leem-se de frente e de lado. **De costas o avental não se vê:** aí contam o anel e o leque da vassoura.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 3 954 |
| cabelo | `cabelo`, `sobrancelha` | calota à vista na testa, riscada ao meio; sob o lenço não há nada | `Head` | 160 |
| camisa | `manga_*`, `rolo_*`, `gola` | manga larga franzida na cava, rolo abaixo do cotovelo; gola com fundo de 45 por dentro | `Arm`, `ForeArm`, tronco | 1 688 |
| saia com corpo | `saia_corpo`, `saia_cintura`, `cava_*` | casca do tronco cosida às mangas vértice a vértice; viés na cava; franzido por cima da fita; laço da frente em cor e relevo | tronco | 1 701 |
|  | `saia`, `saia_avesso` | grade de doze pregas que nascem na fita; avesso nos 120 de baixo; aberta por baixo do avental | `Hips`, `UpLeg`, `sec_saia_*` | 1 834 |
| avental | `avental`, `avental_beirada` | folha medida em arco: cinco pregas que abrem até à barra; as duas barras de tear são tiras próprias, na malha e no atlas | os da saia, no mesmo sítio | 992 |
| avental (fita) | `fita` | fita de 22, nó, duas asas e duas pontas de 180 e 165 | cintura; pontas com a saia | 872 |
| sapatos | `sapato_*`, `meia_*` | casca do pé e sola; meia até sob a barra | `Leg`, `Foot`, `ToeBase` | 862 |
| lenço da cabeça | `lenco`, `lenco_barra`, `lenco_no`, `lenco_ponta` | casca justa com rugas que saem do nó; ponta que pousa nas costas | `Head`; a ponta `Head` e `Spine2` | 1 380 |
| rodilha | `rodilha` | Props | `sec_rodilha` | 680 |
| vassoura | `vassoura` | Props | `sec_arma` | 1 576 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 465 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. `saia__avesso`, `lenco__avesso` e afins são os versos. Cores e relevo do atlas
são provisórios; mancha de mão molhada, vinco de dobrado em quatro, pó da barra, laço do corpete e costuras já estão no sítio certo.

## Variações: o que a malha já aceita
- **Saia, lenço e cabelo:** faces separáveis por `superficie` (`saia`, `lenco`, `cabelo`; a sobrancelha é `cabelo`). O fundo do anel é `lenco__fundo`, à parte do lenço.
- **Riscas:** `avental__palha` e `avental__castanho`, em duas ilhas só delas (uma por barra), sem linho lá dentro. A ourela de 2 a 3 à volta do avental é `avental`, com a cor da risca na textura.
- O atlas de agora é provisório e **não** junta cada peça num retângulo só, como o design pede: quem fizer a textura final empacota assim, ou grava uma máscara por `superficie`.

## Para o Animador
As poses estão em `pose.POSES`; todas se podem chamar com `c.pecas` montado.
- **Vassoura:** `pose.vassoura(ps, PR.matriz(palma_mm, direção, face, s), s_dir, s_esq, sinal=(d, e))` leva as palmas ao cabo e fecha os dedos. `sec_arma`: origem em s 470, +Z para o molho, +X a face larga.
- **Pegas, em mm a partir da ponta do cabo:** parada, direita 470 e esquerda 190. Andar e correr, direita 700. `attack`, direita 560 e esquerda 120. `hit`, 560 e 190. `alert` e queda, direita 620.
- **A direita troca de pega.** Parada e `attack`: polegar para a **ponta** do cabo. Andar, correr, `hit`, `alert` e queda: polegar para o **molho**. Ao contrário, o punho dobra mais de 60°. Dê 3 ou 4
  quadros à mão para rodar no cabo, com a esquerda a segurá-lo. A esquerda vai ao contrário no `attack` (polegar para o molho).
- **Posições provadas** (mm, palma direita; direção do molho):

  | Ação, quadro | Palma direita | Direção, ou centro do molho (s 1250) | Tronco |
  |---|---|---|---|
  | parada | (-22, -277, 941) | (-0,387; -0,227; -0,894) | a prumo; cabeça 5° à direita |
  | `walk-loop`, contato | (-330, -80, 880) | (-0,05; 0,35; 0,935) | a prumo |
  | `run-loop`, contato | (-300, -60, 900) | (-0,05; 0,60; 0,80) | 10° à frente; punho esquerdo em (165, -300, 845) |
  | `attack`, 8 | (-240, -372, 1080) | centro (-850, -420, 1250) | bacia 10° + tronco 30° à direita |
  | `attack`, 14 a 15 | (172, -351, 1198) | centro (0, -1000, 1360) | bacia 10° + tronco 25° à esquerda; pé direito 120 à frente do outro |
  | `attack`, 20 | (60, -390, 1130), só ela | centro (660, -705, 1250) | bacia 12° + tronco 34° à esquerda |
  | `hit` | (20, -300, 1270) | (-0,42; -0,16; 0,89) | 7° atrás; cabeça 36° à esquerda; pé direito recua 120 |
  | `alert`, 13 | (-380, -200, 1400) | (-0,06; -0,05; 0,996) | a prumo; palma esquerda em (72, -158, 1400) |

- **No `attack`, a esquerda larga o cabo** entre o 16 e o 18 e volta a pegar no recuo: com as duas mãos a s 120 e 560, no 20 o cabo atravessava a barriga.
- **`sec_rodilha`** (filho de `Head`): parada em 0. No `alert` provei 15 para cima. Na `death` sai da cabeça por matriz: `pose._cai_rodilha(ps, x, y)` deita o anel no chão. O fundo escuro vai com ele.
- **`sec_saia_*`:** de pé, `comum/pose.soltar_saia` (já dentro de `pose.fim`), com `FF` filho de `F` e `TT` de `T`. O avental usa os mesmos pesos da saia e não se separa dela.
- **Coxa dobrada a mais de 40°:** `pose.no_colo(ps, desce)`: `FE` e `FD` copiam giro **e posição** das coxas, `F` a média. **Entre `FE`/`FD` e `T` não abra mais de 150°:** com 163° o pano dobra sobre si e escurece.
- **Queda:** ajoelhada, `T` 46° e `TT` 8°; a barra da frente fica 275 abaixo do chão, que a tapa. De lado, a saia de baixo entra 116: assente-a com `FE` e `FF`.

## Poses testadas (mm; cheia, e leve entre parênteses quando muda)
Perna × saia e saia × avental: menor folga, e quantos pontos furam. O resto é a distância menor.

| Pose | Perna × saia | Saia × avental | Cabo ao tronco | Cabo à saia | Cabo à cabeça | Molho ao corpo | Ponta do lenço às costas |
|---|---|---|---:|---:|---:|---:|---:|
| parada | 11, 0 de 108 | 2, 0 de 314 | 54 (80) | 83 (71) | 122 | 123 (127) | 7 (8) |
| passo (`walk-loop`) | 11, 0 de 128 | 2, 0 de 311 | 120 (127) | 60 (72) | 296 (287) | 104 (116) | 7 |
| corrida (`run-loop`) | 4, 0 de 128 | 1, 0 de 310 | 117 (161) | 66 (72) | 317 (314) | 161 (164) | 2 (3) |
| arma (`attack`, 8) | 11, 0 de 123 | 2, 0 de 313 | 167 (199) | 161 (207) | 359 (362) | 412 | 2 (4) |
| golpe (`attack`, 14 a 15) | 11, 0 de 123 | 2, 0 de 314 | 64 (119) | 185 (240) | 188 (202) | 298 | 7 |
| remata (`attack`, 20) | 11, 0 de 125 | 2, 0 de 313 | 51 (70) | 159 (188) | 236 (240) | 503 (505) | 1 (0) |
| dano (`hit`) | 11, 0 de 123 | 2, 0 de 313 | 128 (161) | 68 (69) | 230 (270) | 296 (299) | 6 (10) |
| alerta (`alert`, 13) | 11, 0 de 108 | 2, 0 de 314 | 194 (185) | 105 | 283 (325) | 335 (333) | 8 |
| cabeça 40° à esquerda, 25° para baixo | 11, 0 de 108 | 2, 0 de 314 | 54 (80) | 83 (71) | 57 (60) | 123 (127) | 7 (12) |
| cabeça 40° à direita, 25° para baixo | 11, 0 de 108 | 2, 0 de 314 | 54 (80) | 83 (71) | 145 (146) | 123 (127) | 1 (4) |
| braços erguidos (prova) | 11, 0 de 106 | 2, 0 de 313 | 438 (454) | 720 (726) | 343 (336) | 518 (520) | 8 |
| ajoelhada (`death`, a cair) | 8, 0 de 81 | 2, 0 de 313 | 141 (161) | 26 (126) | 385 (414) | 409 (413) | 5 (8) |
| sentada no chão (prova) | -2, 1 de 137 | -19, 28 de 297 | 246 (253) | 51 (54) | 603 (609) | 255 (247) | 6 (7) |
| deitada de lado (`death`, repouso) | -14, 5 de 125 | -37, 32 de 306 | 274 (271) | 264 (262) | 710 (683) | 511 (518) | 11 (9) |

Parada: 931 de largo com a vassoura, 565 à frente, 284 atrás. Barra a z 91, solas a 0, molho a 4 do chão. Passo e corrida: 445 e 523 à frente (o design pede até 600).

## Ossos extras
`sec_arma` (filho de `RightHand`, na palma), `sec_rodilha` (filho de `Head`, no centro da base do anel), `sec_saia_FE`/`FD` (filhos de `Hips`, em (±100, -150, 850)), `sec_saia_F` (0, -170, 850) com `sec_saia_FF`
(0, -225, 470), e `sec_saia_T` (0, 120, 850) com `sec_saia_TT` (0, 185, 470). Todos aceitam giro, posição e escala.

Na T-pose a vassoura está deitada para a frente, na palma. No `_mixamo.fbx` ela vai com `RightHand`, a rodilha com `Head` e a saia com `Hips` e `UpLeg`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `elvira-moreiras_mixamo.fbx`. As ações voltam sem rodilha nem saia animadas: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `elvira-moreiras.glb` ou `_leve.glb` (longe, muitas em cena).

## Desvios do design
- **Corpo:** com os alvos do design saía magra e de cara dura. `pecas.ALVOS` alarga anca, cintura e antebraço e arredonda o rosto.
- **Rodilha 50 mais atrás** (y -50, e não 0) e 13 mais baixa (base a z 1545): é o alto do crânio dela. O alto do lenço achata sob o anel e o fundo escuro sobe para ficar sempre acima do pano.
- **Vassoura na T-pose:** deitada, com o molho do lado do polegar, para a frente, como o pau do Brás.
- **`attack`, 20:** centro do molho a (660, -705), e não (700, -560), e uma mão só.
- **Repouso da `death` a 470 de alto,** e não 400: é a saia sobre a anca, de lado.
- **`death`, 20:** provada de joelhos, os dois no chão. Com um só, a saia comprida não assenta.
- **`sec_saia_T`** a y 120, e não 165: é onde o pano cai.
- **Barras e fita:** a fita tem 22, e não 20. Uma malha só, sem partes de ligar.
- **Câmera:** as provas são a 42°, como manda a fila; o design ainda fala em 52°.

## Limites conhecidos
- **Cabeça para baixo a 42°:** visto de cima, o anel tapa a testa e os olhos. A cara lê-se só de perto ou em `alert`.
- **Ourelas do avental:** de costas veem-se 10 a 20 de avental de cada lado, um pouco afastados da saia. É o pano a passar de prega em prega.
- **Deitada (repouso da `death`):** o avental entra na saia até 37 em 32 pontos, entre as coxas dobradas, e a perna passa a saia 14 em 5. Nas imagens não se vê buraco; confirme ao assentar o pano.
- **Sentada:** o avental entra 19 na saia e os sapatos 66 no chão. É só prova.
- **`hit`:** o bico do pé recuado entra 8 no chão.
- **Leve:** olhos borrados e molho num só volume; de perto, use a cheia.
- **Tronco × corpete:** a medida acusa a axila, debaixo da manga; a pele ali não existe.

## Dúvidas para o Designer
1. A vassoura fica com a esquerda solta do 16 ao 22 do `attack`, ou prefere que as duas mãos se juntem na ponta do cabo?
