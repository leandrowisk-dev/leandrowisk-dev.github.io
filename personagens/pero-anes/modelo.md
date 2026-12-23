# Pero Anes: modelo

O velho do mangual. O que é dele está em `pecas.py`; touca, calça, mangas, sapatos e gola vêm dos módulos de `../camponeses/comum/`.
Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/pero-anes/modelo.py                      # cheia, leve, imagens e medidas (~20 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 913 (limite 18 000) | 11 679 | 2048, 63% ocupado | 1,0 px/mm | 52 + 8 | 4, soma 1,0 |
| Leve | 4 984 (limite 5 000) | 3 413 | 512, 59% ocupado | 0,25 px/mm | 52 + 8 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura em pé 1,606 (design 1,60). `_mixamo.fbx`: só os 52 ossos.

## Curvado pela pose, não pela malha
O descanso é T-pose reta. A corcunda são 23° somados em `Spine`, `Spine1` e `Spine2` (`MEIA`, em `pecas.py`). A camisa foi desenhada **já com o tronco curvado**
e trazida de volta ao descanso: é na pose dele que ela cai a prumo, sobra na frente e assenta nas costas. Em pé e reto ela fica um pouco funda nas costas, como deve.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*` (com o antebraço), `tornozelo_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 4 520 |
| `cabelo` | `cabelo`, `sobrancelha`, `sobrancelha_fios` | só o que sai da touca; barba rala pintada | `Head` | 297 |
| `camisa` | `camisa_corpo`, `camisa_gola` | casca dos ombros, gola franzida com dezesseis pregas | corpo | 1 485 |
| | `camisa_frente`, `camisa_costas`, `camisa_beira_*`, `camisa_avesso_*` | duas folhas emendadas na casca, abertas dos lados de z 720 para baixo; três foles na frente, três ondas atrás; parede e verso | tronco, `Hips`, `UpLeg`, `sec_camisa_*` | 2 164 |
| | `manga_*`, `manga_boca_*` | tubo largo arregaçado, com verso | `Arm`, `ForeArm` | 1 856 |
| `calca` | `calca_*`, `calca_boca_*`, `remendo_joelho`, `remendo_canela` e pontos | dois gomos por perna, apertados abaixo do joelho | `Hips`, `UpLeg`, `Leg` | 1 808 |
| `cordoes_de_joelho` | `cordao_*` | volta, nó e pontas | `Leg` | 424 |
| `sapatos` | `sapato_*`, `tira_*` | casca do pé e sola; calcanhar pisado | `Leg`, `Foot`, `ToeBase` | 1 060 |
| `touca` | `touca`, `touca_barra`, `touca_fita`, `touca_no`, `touca_pontas` | duas metades com costura, fita sob o queixo | `Head`; pontas em `sec_touca` | 1 751 |
| `alecrim` | `alecrim` | Props; rígido, com os pesos de **um só ponto** da camisa | os desse ponto | 255 |
| `cabo`, `elo`, `pirtigo` | os mesmos | Props | `sec_arma`, `sec_elo`, `sec_pirtigo` | 1 682 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 612 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são provisórios.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × camisa | Cabo à camisa | Mão direita / esquerda à camisa | Touca à gola | Costas à camisa | Sola |
|---|---:|---:|---|---:|---:|---:|
| parada | 8,7 (0 de 195) | 111 | 113 / 274 | 22,6 | 17,5 | 0,0 |
| passo | 7,4 (0 de 216) | 92 | 93 / 258 | 22,6 | 17,5 | -11,0 (ponta do pé de trás) |
| golpe (58°) | 5,0 (0 de 220) | 103 | 170 / 331 | 22,6 | 13,0 | 0,0 |
| alerta (cabeça a 40°) | 8,7 | 111 | 113 / 274 | 21,0 | 17,5 | 0,0 |
| reto (0°) | 1,5 (0 de 201) | 186 | 158 / 167 | 32,2 | 19,9 | 0,0 |
| ajoelhado | 8,1 (0 de 203) | | | 23,4 | 17,8 | 32,3 |
| sentado | -14,5 (30 de 180) | | | 27,1 | 16,1 | |
| deitado (`death`) | 8,3 (0 de 232) | | | 26,6 | 17,2 | não assentado |
| agachado fundo (fora do jogo) | -27,1 (39 de 226) | | | 22,6 | 17,5 | 0,0 |

"Perna" é a do corpo inteiro, que não existe sob a camisa. Na parada o pírtigo pende a 259 do chão.
Pano esticado (1 = medida de descanso; pior ponto): costas 1,65 na parada e 2,43 no golpe; frente 3,4 e 3,7, no fundo de um fole; axila 3,6 e 3,9.
Dedos no cabo, da falange do meio para a ponta: de -1,4 a 0,8 na parada; no golpe o indicador esquerdo entra 4,4.

## Pesos e ossos extras
- Cadeia do mangual: `sec_arma` (palma direita, +Z para o elo) → `sec_elo` → `sec_pirtigo`. O elo e o pírtigo pendem pela gravidade em toda pose que não é golpe.
- `sec_camisa_FE/FD/TE/TD`: pivô em z 850, até a barra. A frente já segue a coxa em 78% e o lado em 82%; o osso só acrescenta.
- `sec_touca`: as duas pontas da fita, filho de `Head`; pendem a prumo.
- Os oito aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado com o forro, ou material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `pero-anes_mixamo.fbx`. As ações voltam **com o tronco reto** e sem pano nem mangual animados: some a `MEIA` e complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `pero-anes.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- Golpe: a palma direita foi para (-200, -430, 790), 70 mais para fora. Em x -130 o pé do cabo entra na anca.

## Limites conhecidos
- Leve: sem fios de sobrancelha nem pontos de remendo.
- `acerto.py` (chamado no fim de `modelo.gerar`) move 56 vértices da leve: o avesso da manga não fura mais o cotovelo esquerdo, e a axila e a gola fecham atrás do ombro. UV, pesos e triângulos não mudam. Na axila resta uma face de ~5 mm, vista de perto.
- Reto ou de braços erguidos a camisa está fora do seu desenho: um pedaço do forro pode aparecer na frente, embaixo.

## Dúvidas para o Designer
- Nenhuma.
