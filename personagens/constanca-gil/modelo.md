# Constança Gil: modelo

Ceifeira, irmã do Estêvão. O que é dela está em `pecas.py`; saia apanhada, lenço, mangas e sapatos vêm dos módulos
de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/constanca-gil/modelo.py                  # cheia, leve, imagens e medidas (~8 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 957 (limite 18 000) | 10 385 | 2048, 56% ocupado | 0,85 px/mm | 52 + 10 | 4, soma 1,0 |
| Leve | 4 965 (limite 5 000) | 3 240 | 512, 55% ocupado | 0,21 px/mm | 52 + 10 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Topo do chapéu em z 1 655 (corpo 1,63; teto do design 1 690); copa enfiada 48 mm no lenço, aba de 336.
`_mixamo.fbx`: só os 52 ossos. Saia presa 534 mm de largura (design 540); barra de baixo 532 (520).
UV: 55 texels repetidos em 4 milhões, quase todos nas dobras das mãos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 494 |
| `cabelo` | `cabelo`, `sobrancelha` | mechas em telhado, só nas têmporas | `Head` | 158 |
| `lenco` | `lenco`, `lenco_borda`, `lenco_queda` | casca com abertura do rosto, lábio varrido, queda com frente e verso | `Head`, `Neck`, `sec_lenco` | 1 432 |
| `chapeu` | `chapeu` (com cordão e nó) | Props | `Head` | 1 422 |
| `camisa` | `camisa_*`, `punho_*` | manga com três dobras, punho virado | corpo | 976 |
| `vestido_corpo` | `vestido_*`, `manga_*`, `rolo_*` | casca com ponte no busto, franzido que nasce no cinto | corpo | 2 439 |
| `saia_presa` | `saia_presa`, `presa_avesso`, `saia_aba`, `remendo*` | catenárias entre dois pontos presos a ±60°, gomo, leque com avesso; atrás cai do cinto | `Hips`, `UpLeg`, `sec_saia_*` | 3 392 |
| `saia_de_baixo` | `saia_de_baixo`, `saia_avesso` | 12 pregas do cós à barra; sob a saia presa ela não existe | idem | 860 |
| `meias`, `sapatos` | `meia_*`, `sapato_*`, `tira_*` | anéis com rugas; casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 612 |
| `cinto` | `cinto` | cinta, nó e duas pontas | `Hips`, `sec_saia_*` | 476 |
| (sem peça) | `forro` | versos que alguma pose mostra, 0,8 mm para dentro (`comum/avesso.py`): com uma face só, o avesso saía preto | os da peça de fora | 164 |
| `dedais`, `foice` | idem | Props (`props.py`) | `LeftHandMiddle2/Ring2/Pinky2` (o cordão, `LeftHand`), `sec_arma` | 1 532 |

Superfícies para Materiais (nomes do design, atributo de face `superficie` e função em `comum/superficies.py`):
`pele olhos cabelo linho ruivo ruivo__avesso aveia aveia__avesso couro palha palha__cana madeira ferro ferro__fio`.
Cor, relevo e rugosidade finais do atlas: `materiais.md`.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × saia de baixo | Saia de baixo × presa | Giro F1/T1/E1/D1 | Giro F2/T2/E2/D2 |
|---|---:|---:|---|---|
| parada | 0,4 (0 de 119) | 4,1 (0 de 583) | 26 / 0 / 0 / 0 | 1 / 1 / 1 / 16 |
| passo largo | 1,3 (0 de 140) | 0,8 (0 de 573) | 26 / 4 / 0 / 0 | 6 / 44 / 0 / 10 |
| braços erguidos | 5,7 (0 de 153) | 4,1 (0 de 569) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| agachado fundo (fora do jogo) | -31,4 (19 de 90) | -16,2 (35 de 666) | 78 / 0 / 16 / 22 | 56 / 0 / 1 / 1 |
| golpe | -0,4 (0 de 116) | -0,9 (1 de 593) | 50 / 0 / 0 / 6 | 1 / 24 / 1 / 45 |

Parada: mão direita a 28,1 do gomo (mínimo 20), foice a 45,2 da saia, sola no chão. Dedais: folga de -0,5 a 0,2 no dedo.
Indicador e médio no cabo com vão de -0,9 a 1,2; anelar até 7,8. Leve: perna × saia sem toque nas três poses de jogo (mínimo 0,9).

## Pesos e ossos extras
- As duas saias usam a mesma função de pesos: andam juntas.
- `sec_saia_F1/T1/E1/D1` (pivô z 720) e `F2/T2/E2/D2` (z 470). O painel da frente cobre as duas coxas, até 62° de cada lado.
- Animação: gire o 1 até a coxa caber e devolva 100% no 2 (mesmo ângulo, sinal contrário), para o pano cair do joelho na vertical.
- A frente e o lado seguem até 90% da coxa entre z 740 e 600; daí para baixo mandam os painéis.
- `sec_lenco`: a queda da nuca. `sec_arma`: palma direita, +Z para a lâmina, fio em -Y local.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `constanca-gil_mixamo.fbx`. As ações voltam sem saia animada: complete os `sec_saia_*`.
- **Web:** three.js `GLTFLoader`, `constanca-gil.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- `sec_saia_F1` vai a 50° no golpe (o design dizia 45; o Diretor liberou até 75).
- Chapéu maior que o design (copa 170 × 196, aba 336): com 165 ele só pousava na cabeça.
- Cano do sapato em z 115, mais alto que "boca aberta": com ele baixo a meia furava na dobra do pé.
- Punho direito com a pega 25° oblíqua, para a câmera de 52° ver o arco da foice.

## Limites conhecidos
- Agachado fundo não é pose de jogo: a coxa atravessa a saia.
- Leve: a boca é uma linha escura e o desenho do rosto é duro de perto.
- Passo largo, de costas: a panturrilha direita encosta e mancha a saia num ponto de ~20 mm; na animação, dê mais 3° a 5° em `sec_saia_T2`.
- Vento e corrida: `sec_saia_*` só foi testado nas cinco poses da tabela.
- O `forro` cobre os versos vistos na parada, no passo e no golpe, de frente, de costas, dos lados e de cima. Câmera por baixo ainda acha versos.
