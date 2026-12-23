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
| Cheia | 17 985 (limite 18 000) | 11 296 | 2048, 56% ocupado | 0,56 px/mm | 52 + 6 | 4, soma 1,0 |
| Leve | 4 980 (limite 5 000) | 3 446 | 512, 53% ocupado | 0,18 px/mm | 52 + 6 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,771 m com o cabelo (corpo 1,74). `_mixamo.fbx`: só os 52 ossos.
Bloco do colete 588 mm de ombro a ombro (design 600); barra da túnica 497 mm.
UV: 163 texels repetidos em 4 milhões (dobras de mão, bota e barba; 11 na leve), nenhum em peça visível de longe.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 357 |
| `cabelo`, `barba` | `cabelo`, `barba`, `sobrancelha` | calota com tufos + mechas em telhado | `Head` | 2 011 |
| `camisa` | `camisa_gola` e o linho do rolo | tira em pé com lábio | corpo | 160 |
| `tunica` | `tunica_*`, `manga_*`, `rolo_*` | casca com ponte no tronco; saia de 11 pregas desiguais que nascem no cinto, na frente também; rolo com voltas | corpo, `UpLeg`, `sec_tunica_*` | 3 214 |
| `calca` | `calca_*`, `remendo*` | anéis com rugas atrás do joelho e sobre a bota | `UpLeg`, `Leg` | 1 488 |
| `botas` | `bota_*`, `tira_bota_*` | casca do pé, sola pelo contorno | `Foot`, `ToeBase` | 1 310 |
| `colete` | `velo`, `mechas`, `beirada`, `couro_dentro` | almofada de velo sobre couro, mechas soltas só no contorno, beirada varrida, forro que fecha a cava | tronco (25% do braço na ponta do ombro, em transição larga) | 4 374 |
| `cinto` | `cinto`, `fivela` | cinta que afunda o velo; fivela de Props | `Hips` | 668 |
| (sem peça) | `forro` | versos que alguma pose mostra, 0,8 mm para dentro (`comum/avesso.py`): com uma face só, o avesso saía preto | os da peça de fora | 69 |
| `cunha`, `machado` | idem | Props (`props.py`) | `sec_cunha`, `sec_arma` | 1 334 |

Superfícies para Materiais (nomes do design, atributo de face `superficie` e função em `comum/superficies.py`):
`pele olhos cabelo linho ruivo ruivo__avesso castanho couro couro__camurca velo velo__mecha madeira madeira__carvalho ferro ferro__olho ferro__aco ferro__fio`.
Cor, relevo e rugosidade finais do atlas: `materiais.md`.

## Poses testadas (mm; negativo = atravessa)
| Pose | Calça × túnica | Giro dos painéis F/T/E/D | Gola × pescoço |
|---|---:|---|---:|
| parada | -1,0 (2 de 153) | 0 / 0 / 9 / 14 | -0,9 |
| passo largo | 0,5 (0 de 189) | 0 / 1 / 1 / 1 | -2,4 |
| braços erguidos | 3,2 (0 de 163) | 0 / 0 / 0 / 0 | -0,7 |
| agachado fundo (fora do jogo) | -46,2 (58 de 141) | 43 / 0 / 1 / 55 | -0,9 |
| golpe | -5,6 (8 de 105) | 0 / 0 / 20 / 37 | -3,0 |

Parada: cabo a 186 do velo (mínimo 45), mãos a 148 (mínimo 10), antebraço direito a 2,3 do velo, sem entrar;
cunha a 1 do velo, sola no chão. Punho direito: 26° de torção e 29° de dobra (o antebraço gira 34°); esquerdo: 1° e 5°.
Indicador e médio no cabo com vão de 2,3 a 4,4 mm; os mínimos ficam ~5 soltos.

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
- Machado cerca de 105 mm para a direita dele, 120 à frente e 5 a 20 abaixo do alvo da parada: com o corpo mais fundo, o antebraço entrava no velo.
- Remendo centrado na patela (60 mm abaixo da junta do joelho), não na junta.
- Barra da túnica com 497 mm em vez de 560 e abertura lateral desenhada (aba sobre aba), não recortada: vazada, mostrava a calça.
- Ruivo ×0,90 do valor do design, provisório.

## Limites conhecidos
- Agachado fundo não é pose de jogo: a coxa atravessa a túnica.
- Golpe: a coxa esquerda ainda toca a barra da túnica (até 6 mm, uma ponta visível de perto); mais 3° em `sec_tunica_E` resolvem.
- Leve: pontos escuros de 2 a 3 mm atrás da orelha e na ponta de uma ou outra mecha; o velo só tem 40 mechas.
- O `forro` cobre os versos vistos na parada, no passo e no golpe, de frente, de costas, dos lados e de cima. Câmera por baixo ainda acha versos.
- A mão tem poucos triângulos na ponta dos dedos: de muito perto se veem as facetas.

## Dúvidas para o Designer
1. A abertura lateral de 120 precisa abrir de verdade no passo? Hoje é desenho e relevo.
