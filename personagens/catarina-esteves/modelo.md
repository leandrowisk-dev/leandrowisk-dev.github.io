# Catarina Esteves: modelo

A lavadeira do batedor. O que é dela está em `pecas.py`, o manto em X em `manto.py` e as poses em `pose.py`; o resto vem de `../camponeses/comum/`.
Nasceram com ela `comum/saia_perna.py` (pesos e ossos de uma coluna de saia por perna, que a Guiomar também usa) e `comum/acabamento.py` (rosto de
mulher, canto do olho, frestas, avesso de manga). Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/catarina-esteves/modelo.py               # cheia, leve, imagens e medidas (~20 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 931 (limite 18 000) | 10 324 | 2048, 63% ocupado | 0,84 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 950 (limite 5 000) | 3 105 | 512, 53% ocupado | 0,20 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura em T-pose 1,547 com o nó do lenço (design ~1,55); na parada, 1,516. Barra do vestido 658 (design 640).
Na parada ocupa 0,76 × 0,91 m. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*` (com o antebraço), `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 4 132 |
| `cabelo` | `cabelo`, `cabelo_solto`, `sobrancelha` | calota escura na testa e na nuca; mechas soltas | `Head` | 577 |
| `lenco` | `lenco`, `lenco_barra`, `lenco_no`, `lenco_pontas`, `lenco_fresta` | pano que veste o crânio, da nuca para a testa; nó de três voltas e duas pontas tesas; tira escura que fecha a borda | `Head`; pontas em `sec_lenco` | 1 728 |
| `gola` | `gola`, `vestido_fresta` | gola interna funda (`comum/gola.py`) | pescoço e tronco | 420 |
| `vestido` | `vestido_corpo`, `vestido_gola`, `manga_*`, `manga_boca_*` | casca reta, com ponte no busto; manga costurada no ombro, cortada acima do cotovelo, com avesso fundo | corpo | 2 742 |
| | `vestido_saia`, `saia_avesso`, `remendo`, `remendo_ponto` (os dois últimos só na cheia) | dez pregas secas que viram sete tubos molhados na linha da água | `Hips`, `sec_saia_*`, `UpLeg` | 1 516 |
| `saia_de_baixo` | `saia_de_baixo` | só a barra, 25 à vista | idem | 120 |
| `faixa` | `faixa` | duas voltas de linho | tronco | 480 |
| `manto` | `manto_E`, `manto_D`, `manto_no`, `manto_pontas` | duas metades que saem dos rins, cruzam no peito e nas costas e atam atrás; beirada até a roupa | tronco (no máximo 30% do braço); pontas em `sec_manto` | 3 228 |
| `meias`, `sapatos` | `meia_*`, `sapato_*`, `tira_*` | casca do pé e sola, bico de 112 | `Leg`, `Foot`, `ToeBase` | 1 278 |
| `cordel` | `cordel` | Props | `sec_cordel` | 610 |
| `batedor` | `batedor` | Props | `sec_arma` | 884 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 216 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são provisórios. O vestido debaixo
do manto não existe, salvo onde alguma pose o mostra (axila). As mostras foram feitas com material de **uma face**: as beiradas de baixo do manto são pano de duas.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × saia | Cabo ao vestido | Mão direita / esquerda ao pano | Cabeça × lenço | Sola |
|---|---:|---:|---|---:|---:|
| parada | 2,2 (0 de 125) | 70 | 89 / 47 | 8,4 | 0,0 |
| passo | 3,0 (0 de 122) | 58 | 112 / 42 | 8,8 | -22 (ponta do pé de trás) |
| golpe (quadro 14) | 3,8 (0 de 109) | 43 | 149 / 49 | 8,8 | 0,0 |
| erguido (quadro 22) | 2,5 (0 de 124) | 175 | 122 / 117 | 8,4 | -3,5 |
| alerta (cabeça a 40°, mão no cordel) | 2,2 (0 de 125) | 14 | 135 / 12 | 8,4 | 0,0 |
| braços erguidos | 13,1 (0 de 90) | | | 8,8 | 0,0 |
| agachado | 1,5 (0 de 85) | | | 8,4 | 0,0 |
| ajoelhado | 14,3 (0 de 64) | | | 8,8 | saia na poça |
| deitado (`death`) | 17,4 (0 de 48) | | | 8,4 | não assentado |

Leve: perna fora do pano 0 em todas; o menor vão é 1,4, no golpe. Dedos no cabo, da falange do meio para a ponta: de -1,1 a 3,7; o indicador esquerdo entra 5,8.
**Nó de 20 no `alert`:** polegar a -0,6, médio a 0,2, indicador a 4,9. A pose está pronta em `pose.pinca`.

## Pesos e ossos extras
- Saia: `sec_saia_FE1/FD1/TE1/TD1` (pivô em z 700) e `…2` (z 420, filhos dos primeiros). `comum/saia_perna.py` tem os pesos, `soltar` (gira os painéis até a perna
  sair) e `no_chao` (prova grosseira da saia pousada).
- `sec_arma`: palma direita (s 195), +Z para a pá, face de bater em -Y. `sec_cordel`: pende reto; no `alert` ele segue a mão.
- `sec_manto`: filho de `Hips`, as duas pontas. `sec_lenco`: filho de `Head`, até 12°.
- Os doze aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces, por causa do manto e do lenço.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `catarina-esteves_mixamo.fbx`. As ações voltam sem pano animado: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `catarina-esteves.glb` ou `_leve.glb` (longe, muitos em cena).

## Limites conhecidos
- Leve: o remendo é só pintado na textura da saia. `sem_placa`, em `modelo.py`, tira a placa e o verso dela depois do atlas, para a UV e os mapas não mudarem; `acerto_manto.json` já está nos índices novos.
- Leve: sem tira no sapato; nó do cordel com quatro lados. Atrás do braço direito a beira do manto mostra o próprio verso.
- Leve: na parada, a manga esquerda passa à frente da beira do manto e a emenda sai em degrau. A saia também abre mais que a da cheia, para livrar a perna.
- No ajoelhado a saia precisa abrir atrás (72° e -24°), senão a sola aparece. Na animação quem faz é `comum/saia.py`.

## Dúvidas para o Designer
- Nenhuma.
