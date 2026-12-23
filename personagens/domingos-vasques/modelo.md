# Domingos Vasques: modelo

Ferrador, martelo na direita e tenaz na esquerda. O que é dele está em `pecas.py`; avental, correias, touca, gola, rolos,
calça e sapatos vêm dos módulos de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/domingos-vasques/modelo.py               # cheia, leve, imagens e medidas (~15 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
Estes arquivos saem sem textura e sem ações. A sequência inteira até o arquivo final está em `animacao.md`, em "Regerar".
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 987 (limite 18 000) | 10 750 | 2048, 61% ocupado | 0,83 px/mm | 52 + 8 | 4, soma 1,0 |
| Leve | 4 989 (limite 5 000) | 3 272 | 512, 52% ocupado | 0,19 px/mm | 52 + 8 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,686 com a touca (design 1,68). Avental até y -278 na barriga.
UV: 38 texels repetidos. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*` (com o braço nu até o rolo), `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 5 316 |
| `bigode` | `bigode`, `bigode_mechas` | volume e mechas que caem | `Head` | 392 |
| `cabelo` | `cabelo`, `sobrancelha` | mechas em telhado; a sobrancelha direita só tem a metade de dentro | `Head` | 327 |
| `calca` | `calca_*` | tubos com rugas de peso | `Hips`, `UpLeg`, `Leg` | 1 080 |
| `sapatos` | `sapato_*`, `tira_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 118 |
| `camisa` | `camisa_corpo`, `camisa_gola`, `camisa_barra`, `camisa_avesso` | casca, gola interna funda, barra de trás com pregas | corpo; barra em `Hips`, `UpLeg`, `sec_camisa_T` | 2 423 |
| `rolos` | `rolo_*` | quatro voltas no alto do braço | `Arm`, `Shoulder` | 704 |
| `avental` | `avental`, `avental_beirada`, `avental_avesso`, `reforco*` | duas abas de couro que caem a prumo da barriga: duas ondas, fenda, três mordidas de fogo, parede e verso em camurça | tronco; `Hips`, `UpLeg` e **uma coluna por perna** | 2 176 |
| `correias` | `correias`, `correia_cintura` | tiras que se curvam sobre o ombro; Y atrás, nó à direita | `Spine2`, `Shoulder`; `Hips` | 1 138 |
| `touca` | `touca`, `touca_barra` | duas metades com costura | `Head` | 979 |
| `ferradura` | `ferradura` | Props; pesos do couro em que está cravada | tronco | 270 |
| `martelo` | `martelo` | Props | `sec_arma` | 686 |
| `tenaz` | `tenaz`, `tenaz_b` | Props, duas metades | `sec_tenaz`, `sec_tenaz_b` | 992 |
| (sem peça) | `forro` | versos que alguma pose mostra, 0,8 mm para dentro (`comum/avesso.py`) | os da peça de fora | 386 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo finais: ver `materiais.md`.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × avental | Camisa × avental | Tenaz / martelo ao avental | Martelo à tenaz | Sola |
|---|---:|---:|---|---:|---:|
| parada | -1,5 (1 de 86) | 6,8 (0 de 216) | 51 / 100 | 204 | 0,0 |
| passo | 3,0 (0 de 115) | 10,0 (0 de 216) | 110 / 317 | 609 | 1,1 |
| golpe | -4,4 (7 de 102) | 4,9 (0 de 219) | 24 / 237 | 52 | 0,0 |
| alerta (cabeça a 40°) | igual à parada | igual | 51 / 100 | 204 | 0,0 |
| ajoelhado | -3,1 (8 de 60) | 10,0 (0 de 221) | | | 45,9 |
| deitado (sentado, `death`) | -47,9 (105 de 272) | -49,1 (13 de 255) | | | -56,9 |
| agachado fundo (fora do jogo) | -47,4 (13 de 48) | 9,6 (0 de 220) | | | 0,0 |

"Perna" é a do corpo inteiro, que não existe na malha do jogo. Dedos no martelo, da falange do meio para a ponta: de -1,2 a 0 (indicador -2,7); polegar de 0,4 a 3,6.

## Mão da tenaz
| Abertura | Mão | O que acontece |
|---|---|---|
| 5° (parada) | na pega do design | polegar na haste `a`; indicador a 3, médio encostado e anelar a 5 da haste `b`; mínimo a 26 |
| 14° (golpe) | 100 mm mais perto do rebite (`_maos(..., sobe=.10)`) | indicador e médio a 5, anelar a 17, mínimo a 43 |
| 14 a 16° | na pega do design | os dedos **não alcançam** a haste `b` (médio a ~35) |

Na animação a mão fica parada: a tenaz abre no máximo 8° (decisão do Diretor), e `sec_tenaz` não recua.
`props.abertura(graus)` dá as matrizes dos dois ossos.

## Pesos e ossos extras
- `sec_avental_E1/D1` (pivô z 900) e `E2/D2` (z 500). Até 60 mm do meio os pesos se misturam; da fenda (z 560) para baixo cada aba tem só o osso do seu lado.
- Animação: gire o 1 com a coxa do lado e devolva ~75% no 2: o couro volta ao prumo. Sentado, cada aba segue a coxa inteira.
- `sec_camisa_T`: barra de trás. `sec_arma`: palma direita, +Z para a cabeça do martelo. Os 8 aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces: o `.glb` já vem assim; no `.fbx`, desligue o backface culling.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `domingos-vasques_mixamo.fbx`. As ações voltam sem avental animado: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `domingos-vasques.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- **Corpo:** `ALVOS`, em `pecas.py`, soma barriga, braço grosso, perna curta e papada aos alvos de `design.json`, que não foi mexido.
- As duas ferramentas ficam 28 mm mais à frente que nos alvos da pose, juntas, como a nota da pose manda quando a barriga sai maior.
- Avental com 507 mm de lado a lado (design 560 na barra).

## Limites conhecidos
- **Deitado:** a prova é grosseira. O couro toca as coxas e a camisa; assente na `death` com posição e escala dos `sec_avental_*`.
- Ajoelhado: na prova os pés ficam 46 mm no ar.
- Leve: uma mordida de fogo por aba no máximo, rolo sem as voltas, reforço sem pontos.
- O `forro` cobre parada, passo e golpe. Câmera por baixo ainda acha versos.

## Decidido
- A abertura da tenaz fica em 8° e a mão não escorrega nos cabos.
