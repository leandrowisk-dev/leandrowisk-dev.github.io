# Martim Peres: modelo

Lavrador, forcado de freixo atravessado. O que é dele está em `pecas.py`; gola, calça, mangas, sapatos e pregas vêm de
`../camponeses/comum/`. `comum/bocas.py` (bocas e emendas de pano, tornozelo, voltas de fita) e `comum/rosto.py` (pintura do rosto) nasceram com esta dupla.
Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/martim-peres/modelo.py                   # cheia, leve, imagens e medidas (~20 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 973 (limite 18 000) | 10 916 | 2048, 44% ocupado | 0,71 px/mm | 52 + 7 | 4, soma 1,0 |
| Leve | 4 984 (limite 5 000) | 3 128 | 512, 40% ocupado | 0,18 px/mm | 52 + 7 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. UV: 80 texels repetidos. `_mixamo.fbx`: só os 52 ossos.
O atlas ocupa pouco porque a aba do chapéu é um disco grande; Materiais pode ganhar densidade girando essa ilha.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `tornozelo_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe; o pé dentro do sapato, só o peito | os do corpo | 4 259 |
| `cabelo` | `cabelo`, `cabelo_mechas`, `sobrancelha` | cabeça inteira, com a marca do chapéu: ele cai na `death` | `Head` | 713 |
| `camisa` | `camisa_gola`, `punho_*`, `punho_boca_*` | gola interna funda e punhos; o resto não se vê | pescoço e tronco; `ForeArm` | 728 |
| `tunica` | `tunica_corpo` | casca dos ombros, com o osso à flor do pano | corpo | 999 |
| | `tunica_papo` | grade com doze pregas, emendada na casca, que dobra por cima do cinto e volta para dentro | tronco, `Hips` | 960 |
| | `tunica_barra_*`, `tunica_beira_*`, `tunica_avesso_*` | duas abas cruzadas 30 na frente, fenda de z 890 para baixo, parede e verso; barra descosida atrás, à direita | `Hips`, `UpLeg`, `sec_tunica_*` | 1 736 |
| | `manga_*`, `manga_boca_*` | tubo folgado e curto, costurado no ombro caído | `Arm`, `ForeArm` | 1 664 |
| `cinto` | `cinto` | tira, argola, pino e ponta de 260 | `Hips`; ponta na aba esquerda | 592 |
| `calca` | `calca_*`, `calca_boca_*` | justa, curta, joelheira gasta | `Hips`, `UpLeg`, `Leg` | 1 140 |
| `sapatos` | `sapato_*`, `tira_*` | casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 100 |
| `fita` | `fita_voltas`, `fita_no`, `fita_pontas` | duas voltas e meia no pulso esquerdo, nó por baixo | `ForeArm`; pontas em `sec_fita` | 688 |
| `chapeu` | `chapeu` | Props | `sec_chapeu` | 1 782 |
| `forcado` | `forcado` | Props | `sec_arma` | 1 220 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 392 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo finais: ver `materiais.md`.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × túnica | Cabo à túnica | Mão direita / esquerda à túnica | Chapéu aos ombros | Sola |
|---|---:|---:|---|---:|---:|
| parada | 5,9 (0 de 344) | 101 | 67 / 160 | 156 | 0,0 |
| passo | 7,2 (0 de 376) | 88 | 53 / 164 | 159 | -3,4 |
| golpe (quadro 14) | -6,9 (8 de 342) | 66 | 175 / 276 | 138 | -15,2 (ponta do pé de trás) |
| erguido (quadro 26) | -4,4 (3 de 340) | **0,8** | 31 / 262 | 157 | 0,0 |
| alerta (cabeça a 40°) | 5,9 | 101 | 67 / 160 | 173 | 0,0 |
| braços erguidos | 11,3 (0 de 327) | | | 173 | 0,0 |
| ajoelhado | 9,2 (0 de 336) | | | 181 | 0,4 |
| deitado (`death`) | -49,7 (68 de 461) | | | | não assentado |
| agachado fundo (fora do jogo) | -37,4 (34 de 332) | | | | 0,0 |

"Perna" é a da calça ou do corpo inteiro, que não existe sob a túnica. O deitado usa giros fixos: na `death`, assente com `comum/saia.py`.
Dedos no cabo, da falange do meio para a ponta: direita de -1,1 a 3,2; esquerda de -1,2 a 3,7; polegares de 0,2 a 6,9.

## Pesos e ossos extras
- `sec_tunica_FE/FD/TE/TD`: pivô em z 960, até a barra. Até z 1000 o pano é do quadril. A coxa leva ~74% na frente, 50% atrás e 80% dos lados;
  junto da fenda manda o painel. **Parado, os painéis da frente giram 7° para o meio**: é o que fecha a fenda.
- `sec_arma`: palma direita (s 440), +Z para os dentes. `sec_chapeu`: centro da copa, filho de `Head`. `sec_fita`: filho de `LeftForeArm`; as pontas pendem a prumo.
- Os sete aceitam giro, posição e escala. O papo não tem osso: anda com o tronco e o cinto.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces (`doubleSided`).
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `martim-peres_mixamo.fbx`. As ações voltam sem pano animado: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `martim-peres.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- Quadro 14: para a esquerda alcançar s 400, o quadril vai a y -285 e o tronco dobra 24° e 14°. A mão direita dobra 82° no punho: é o limite.
- Quadro 26: com a direita em (-120, -330, 960) o pé do cabo encosta na túnica, à frente da barriga. Leve as duas palmas ~50 para a frente.

## Limites conhecidos
- `acerto.py` (chamado no fim de `modelo.gerar`) move cinco vértices na cheia e quatro na leve: o branco do olho passa por baixo do canto da pálpebra e fecha o risco escuro. UV, pesos, triângulos e contagem não mudam.
- Leve: sem mechas, sem tira no sapato; aba e trança pintadas.
- O `forro` cobre parada, passo e golpe. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- Nenhuma.
