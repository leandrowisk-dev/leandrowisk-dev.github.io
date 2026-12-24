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
| Cheia | 17 952 (limite 18 000) | 10 584 | 2048, 57% ocupado | 0,82 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 996 (limite 5 000) | 3 018 | 512, 48% ocupado | 0,19 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,769 com o lenço (design 1,76). Ombro do vestido 510 mm (design 500),
barra do vestido 632 (600), avental aberto 564 na barra. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 729 |
| `cabelo` | `cabelo`, `cabelo_fundo`, `cabelo_solto`, `sobrancelha` | massa penteada para trás, com risca ao meio; fundo escuro rente ao crânio; quatro fios soltos (dois na leve) | `Head` | 677 |
| `lenco` | `lenco`, `lenco_barra`, `lenco_no`, `lenco_pontas` | pano que veste o crânio, barra virada, nó de três voltas, duas pontas com frente e verso | `Head`, `sec_lenco` | 1 972 |
| `camisa` | `camisa_gola` | gola interna funda (`comum/gola.py`) | pescoço e tronco | 364 |
| `vestido_corpo` | `vestido_corpo`, `vestido_gola`, `manga_*` | casca que faz ponte no busto e afunda um pouco na cintura | corpo | 2 512 |
| `vestido_saia` | `vestido_saia`, `saia_avesso` | 10 pregas atrás e dos lados; sob o avental ela não existe | `Hips`, `UpLeg`, `sec_saia_*` | 1 308 |
| `saia_de_baixo` | `saia_de_baixo` | só a barra, 20 mm à vista | idem | 168 |
| `rolos` | `rolo_*` | três voltas acima do cotovelo | `Arm`, `ForeArm` | 616 |
| `avental` | `avental_peito`, `avental_saia`, `avental_avesso`, `avental_tira` (com laço), `avental_alca`, `remendo*` | folha aberta que pende da tira: três pregas de peso, beirada virada, verso próprio | peito no tronco; saia com a **mesma função de pesos do vestido** + `sec_avental` | 3 530 |
| `sapatos` | `sapato_*`, `tira_*`, `meia_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 280 |
| `carimbo` | `carimbo` | Props; o cordão é medido por cima da gola e do avental reais | `Spine2`, `sec_carimbo` | 546 |
| `pa` | `pa` | Props | `sec_arma` | 908 |
| (sem peça) | `forro` | versos que alguma pose mostra, 0,8 mm para dentro (`comum/avesso.py`) | os da peça de fora | 342 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são os finais (ver `materiais.md`).

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × vestido | Vestido × avental | Cabo ao avental | Mão direita / esquerda ao avental | Sola |
|---|---:|---:|---:|---|---:|
| parada | -11,7 (2 de 141) | 2,9 (0 de 481) | 88 | 33 / 113 | 0,0 |
| passo | -0,6 (1 de 98) | 2,6 (0 de 481) | 56 | 57 / 114 | 1,7 |
| golpe | -2,2 (2 de 100) | 1,4 (0 de 478) | 29 | 126 / 266 | -3,1 |
| alerta (cabeça a 40°) | igual à parada | igual | 88 | 33 / 113 | 0,0 |
| ajoelhado | 14,9 (0 de 51) | -24,8 (68 de 480) | | | -6,0 |
| deitado | 18,9 (0 de 69) | 2,9 (0 de 481) | | | |
| agachado fundo (fora do jogo) | -29,8 (7 de 67) | -0,5 (0 de 480) | | | 0,0 |

"Perna" é a do corpo inteiro, que não existe na malha do jogo; nas poses em pé o toque não aparece.
Dedos no cabo, da falange do meio para a ponta: direita de -1,1 a 1,8; esquerda de -1,1 a 0,7, menos o mínimo, que entra 3,7 na base e fica com a ponta a 8,4.

## Pesos e ossos extras
- `sec_saia_F1/E1/D1/T1` (pivô z 790) e `F2/E2/D2/T2` (z 505); `sec_avental`, filho de `sec_saia_F1`, move os 250 mm da barra do avental.
- Animação: gire o 1 até a coxa caber, devolva ~80% no 2 e dê a `sec_avental` ~60% do que sobrar em F2: ele acompanha o vestido que está por baixo.
- `sec_arma`: palma direita, +Z para o disco. Na T-pose a cauda aponta para -X (ao contrário do Estêvão).
- `sec_lenco`: as duas pontas. `sec_carimbo`: disco e cordão até 110 mm acima dele; daí a 235 passa para `Spine2`.
- Os 12 aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces: o `.glb` já sai assim; no `.fbx`, ligue na engine.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `maria-afonso_mixamo.fbx`. As ações voltam sem saia animada: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `maria-afonso.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- **Corpo:** os alvos de `design.json` davam uma mulher magra e jovem, e a primeira correção lia como homem. `ALVOS` e `MACROS`, em `pecas.py`, dão busto, cintura e quadril, ombro mais estreito e em queda,
  pescoço e queixo mais finos, boca cheia. O design não foi mexido.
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
- Nenhuma. A palma esquerda em s 900 é a pega oficial (decisão do Diretor).
