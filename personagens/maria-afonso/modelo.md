# Maria Afonso: modelo

Padeira, a pá de forno atravessada. O que é dela está em `pecas.py`; avental, lenço, gola, rolos e sapatos vêm dos
módulos de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/maria-afonso/modelo.py                   # cheia, leve, imagens e medidas (~15 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 937 (limite 18 000) | 10 586 | 2048, 58% ocupado | 0,79 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 996 (limite 5 000) | 3 007 | 512, 52% ocupado | 0,19 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,764 com o lenço (design 1,76). Ombro do vestido 510 mm (design 500),
barra do vestido 632 (600), avental aberto 564 na barra. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 976 |
| `cabelo` | `cabelo`, `sobrancelha` | mechas em telhado: testa, têmporas e nuca | `Head` | 363 |
| `lenco` | `lenco`, `lenco_barra`, `lenco_no`, `lenco_pontas` | pano que veste o crânio, barra virada, nó de três voltas, duas pontas com frente e verso | `Head`, `sec_lenco` | 1 971 |
| `camisa` | `camisa_gola` | gola interna funda (`comum/gola.py`) | pescoço e tronco | 364 |
| `vestido_corpo` | `vestido_corpo`, `vestido_gola`, `manga_*` | casca reta com ponte no busto | corpo | 2 533 |
| `vestido_saia` | `vestido_saia`, `saia_avesso` | 10 pregas atrás e dos lados; sob o avental ela não existe | `Hips`, `UpLeg`, `sec_saia_*` | 1 308 |
| `saia_de_baixo` | `saia_de_baixo` | só a barra, 20 mm à vista | idem | 168 |
| `rolos` | `rolo_*` | três voltas acima do cotovelo | `Arm`, `ForeArm` | 616 |
| `avental` | `avental_peito`, `avental_saia`, `avental_avesso`, `avental_tira` (com laço), `avental_alca`, `remendo*` | folha aberta que pende da tira: três pregas de peso, beirada virada, verso próprio | peito no tronco; saia com a **mesma função de pesos do vestido** + `sec_avental` | 3 530 |
| `sapatos` | `sapato_*`, `tira_*`, `meia_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 278 |
| `carimbo` | `carimbo` | Props; o cordão é medido por cima da gola e do avental reais | `Spine2`, `sec_carimbo` | 546 |
| `pa` | `pa` | Props | `sec_arma` | 908 |
| (sem peça) | `forro` | versos que alguma pose mostra, 0,8 mm para dentro (`comum/avesso.py`) | os da peça de fora | 376 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são provisórios.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × vestido | Vestido × avental | Cabo ao avental | Mão direita / esquerda ao avental | Sola |
|---|---:|---:|---:|---|---:|
| parada | -20,4 (3 de 146) | 2,3 (0 de 482) | 69 | 26 / 100 | 0,0 |
| passo | -1,3 (1 de 96) | 2,3 (0 de 484) | 67 | 48 / 137 | 1,5 |
| golpe | -1,5 (1 de 106) | 1,7 (0 de 486) | 30 | 145 / 263 | -3,3 |
| alerta (cabeça a 40°) | igual à parada | igual | 69 | 26 / 100 | 0,0 |
| ajoelhado | 13,9 (0 de 54) | -24,8 (67 de 478) | | | -4,3 |
| deitado | 16,4 (0 de 73) | 2,3 (0 de 485) | | | |
| agachado fundo (fora do jogo) | -30,0 (6 de 69) | 0,8 (0 de 479) | | | 0,0 |

"Perna" é a do corpo inteiro, que não existe na malha do jogo; nas poses em pé o toque não aparece.
Dedos no cabo, da falange do meio para a ponta: direita de -1,1 a 2,3; esquerda de -1,2 a 0,8, menos o mínimo, que entra 3,8 na base e fica com a ponta a 8,4.

## Pesos e ossos extras
- `sec_saia_F1/E1/D1/T1` (pivô z 790) e `F2/E2/D2/T2` (z 505); `sec_avental`, filho de `sec_saia_F1`, move os 250 mm da barra do avental.
- Animação: gire o 1 até a coxa caber, devolva ~80% no 2 e dê a `sec_avental` ~60% do que sobrar em F2: ele acompanha o vestido que está por baixo.
- `sec_arma`: palma direita, +Z para o disco. Na T-pose a cauda aponta para -X (ao contrário do Estêvão).
- `sec_lenco`: as duas pontas. `sec_carimbo`: disco e cordão até 110 mm acima dele; daí a 235 passa para `Spine2`.
- Os 12 aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `maria-afonso_mixamo.fbx`. As ações voltam sem saia animada: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `maria-afonso.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- **Corpo:** os alvos de `design.json` davam uma mulher magra e jovem. `ALVOS`, em `pecas.py`, soma ombro, tronco reto, braço, idade e boca. O design não foi mexido.
- **Pega parada:** palmas em (-262, -178, 1004) e (79, -386, 950), com a esquerda em s 900. Em (121, -353, 922) o braço não chega sem girar o tronco.
- **Sob o avental o vestido não existe** na malha do jogo (furava o pano claro). Inteiro só na versão de trabalho: quem tirar o avental para trocar de roupa parte dela.
- Vestido 32 mm mais largo na barra: é o que os joelhos pedem no golpe.

## Limites conhecidos
- `acerto.py` (chamado no fim de `modelo.gerar`) move 22 vértices na cheia e 9 na leve: fecha os bolsos do cabelo atrás das orelhas, a fresta sob a barra do lenço e o vão do pescoço. UV, pesos, triângulos e contagem não mudam.
- **Ajoelhado:** a prova usa giros fixos; de costas ainda aparece uma lasca de cada sapato na saia, e a barra do avental encosta no vestido. Na `death` assente com `comum/saia.py`.
- Agachado fundo não é pose de jogo: a saia abre em sino.
- Leve: remendo sem pontos, rolo sem as voltas, boca em linha.
- O `forro` cobre parada, passo e golpe. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- A palma esquerda em s 900 fica como oficial da `idle-loop`? A nota da pose já permitia.
