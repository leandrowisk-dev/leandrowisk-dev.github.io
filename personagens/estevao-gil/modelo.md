# Estêvão Gil, "o Cepo": modelo

Lenhador de Vilar do Ermo. O que é dele está em `pecas.py` e `colete.py`; o que serve aos dez camponeses, em
`../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/estevao-gil/modelo.py                    # cheia, leve, imagens e medidas (~8 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 935 (limite 18 000) | 11 159 | 2048, 56% ocupado | 0,71 px/mm | 52 + 6 | 4, soma 1,0 |
| Leve | 4 968 (limite 5 000) | 3 291 | 512, 49% ocupado | 0,17 px/mm | 52 + 6 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,771 m com o cabelo (corpo 1,74). `_mixamo.fbx`: só os 52 ossos.
Bloco do colete 588 mm de ombro a ombro (design 600); barra da túnica 497 mm.
UV: 161 texels repetidos em 4 milhões (dobras de mão, bota e barba; 22 na leve), nenhum em peça visível de longe.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 357 |
| `cabelo`, `barba` | `cabelo`, `barba`, `sobrancelha` | calota com tufos + mechas em telhado | `Head` | 2 003 |
| `camisa` | `camisa_gola` e o linho do rolo | tira em pé com lábio | corpo | 160 |
| `tunica` | `tunica_*`, `manga_*`, `rolo_*` | casca com ponte no tronco; saia de 11 pregas que nascem no cinto; rolo com voltas | corpo, `UpLeg`, `sec_tunica_*` | 3 160 |
| `calca` | `calca_*`, `remendo*` | anéis com rugas atrás do joelho e sobre a bota | `UpLeg`, `Leg` | 1 488 |
| `botas` | `bota_*`, `tira_bota_*` | casca do pé, sola pelo contorno | `Foot`, `ToeBase` | 1 310 |
| `colete` | `velo`, `mechas`, `beirada`, `couro_dentro` | almofada de velo sobre couro, mechas soltas só no contorno, beirada varrida, forro que fecha a cava | tronco (38% do braço na ponta do ombro) | 4 455 |
| `cinto` | `cinto`, `fivela` | cinta que afunda o velo; fivela de Props | `Hips` | 668 |
| `cunha`, `machado` | idem | Props (`props.py`) | `sec_cunha`, `sec_arma` | 1 334 |

Superfícies para Materiais (nomes do design, atributo de face `superficie` e função em `comum/superficies.py`):
`pele olhos cabelo linho ruivo ruivo__avesso castanho couro couro__camurca velo velo__mecha madeira madeira__carvalho ferro ferro__olho ferro__aco ferro__fio`.
Cor, relevo e rugosidade do atlas são provisórios.

## Poses testadas (mm; negativo = atravessa)
| Pose | Calça × túnica | Túnica: pior ponto depois de abrir os painéis | Giro dos painéis F/T/E/D | Gola × pescoço |
|---|---:|---:|---|---:|
| parada | 0,0 (0 de 153) | 0,0 | 0 / 0 / 11 / 10 | -2,1 |
| passo largo | 0,6 (0 de 197) | 0,0 | 0 / 1 / 2 / 1 | -2,4 |
| braços erguidos | 0,0 (0 de 163) | sem giro | 0 / 0 / 0 / 0 | -0,7 |
| agachado (coxa na horizontal) | -46,6 (55 de 141) | -58,2 | 23 / 0 / 1 / 55 | -0,9 |
| golpe, quadro 18 | -5,9 (15 de 126) | -6,7 | 0 / 0 / 18 / 13 | -3,0 |

Parada: cabo a 146 do velo (mínimo 45), mãos a 114 (mínimo 10), cunha a 1 do velo, sola no chão. Dedos no cabo com vão
de -1,4 a 2,9 mm no indicador e no médio; o mínimo da mão direita fica 6 a 10 mm solto. Punho direito: 46° de torção e
46° de dobra. No golpe o fio fica a 292–347 do chão e a 1 012 à frente (design: 350 e 1 000). O antebraço direito encosta na borda do velo (6 vértices, até 26 mm, atrás do cotovelo).

## Pesos e ossos extras
- `sec_arma` na palma direita, +Z para a cabeça do machado, fio em -Y local. Trocar de arma é trocar a malha dele.
- `sec_tunica_F/T/E/D`: painéis com pivô em z 930. A frente e os lados já seguem 78% da coxa; os painéis só completam.
- `sec_cunha`: pêndulo no cinto. Mola em `estudio/guias/rig-tecido-animacao.md`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `estevao-gil_mixamo.fbx`; as ações voltam para o `.fbx` principal pelos nomes `mixamorig:*`.
- **Web:** three.js `GLTFLoader`, `estevao-gil.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- O corpo do `design.json` saía atlético. `CEPO`, em `modelo.py`, soma alvos: pescoço curto e grosso, tronco fundo, barriga, pernas grossas.
- Machado 80 mm para a direita dele, 70 à frente e 40 abaixo do alvo da parada: com o corpo mais fundo, o braço entrava no velo.
- Barra da túnica com 497 mm em vez de 560 e abertura lateral desenhada (aba sobre aba), não recortada: vazada, mostrava a calça.
- Ruivo ×0,90 do valor do design, provisório.

## Limites conhecidos
- Agachado fundo: a coxa levanta a barra e o cinto some atrás dela. Serve para testar peso, não para pose de jogo.
- Leve: pontos escuros de poucos mm na borda esquerda da gola e atrás da orelha; a túnica do ombro emenda com a manga em degrau, e o velo só tem 44 mechas.
- A mão tem poucos triângulos na ponta dos dedos: de muito perto se veem as facetas.

## Dúvidas para o Designer
1. A abertura lateral de 120 precisa abrir de verdade no passo? Hoje é desenho e relevo.
