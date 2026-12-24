# Guiomar Nunes: modelo

A taberneira viúva, do cutelo e da tampa. O que é dela está em `pecas.py` e `pose.py`; gola, mangas, rolos, véu, cinto, sapatos e pregas vêm de
`../camponeses/comum/`. Pesos e ossos da saia: `comum/saia_perna.py`, a mesma função da Catarina, com as medidas dela. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/guiomar-nunes/modelo.py                  # cheia, leve, imagens e medidas (~20 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 863 (limite 18 000) | 10 454 | 2048, 69% ocupado | 0,90 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 992 (limite 5 000) | 3 087 | 512, 60% ocupado | 0,21 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Altura 1,611 com o véu (design 1,60). Barra da saia 896 × 763 (design 860 × 740), a 9 do chão.
Na parada ocupa 0,90 × 0,88 m. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 845 |
| `cabelo` | `cabelo`, `sobrancelha` | dois bandós grisalhos com risca ao meio | `Head` | 404 |
| `veu` | `veu`, `veu_barra`, `veu_rolo`, `veu_queda`, `veu_fresta` | pano justo no crânio, rolo na nuca, queda de cinco pregas com verso próprio, colado na beira | `Head`; queda em `sec_veu` | 1 918 |
| `camisa` | `gola`, `camisa_*`, `punho_*`, `punho_boca_*` | gola interna; manga de linho com três rugas e punho dobrado | corpo, `Arm`, `ForeArm` | 1 296 |
| `vestido` | `vestido_corpo`, `vestido_gola`, `vestido_fresta`, `manga_*`, `rolo_*` | casca reta do busto à barriga; manga costurada no ombro; rolo escuro de três voltas acima do cotovelo | corpo, `Arm`, `ForeArm` | 2 580 |
| | `vestido_saia`, `saia_avesso` | sino de catorze pregas (dez na leve): a frente cai a prumo, os lados e as costas abrem | `Hips`, `sec_saia_*`, `UpLeg` | 3 220 |
| `cinto` | `cinto`, `passador`, `cinto_no` | tira de couro com o passador da argola, feitos juntos; nó atrás | tronco e quadril | 628 |
| `meias`, `sapatos` | `meia_*`, `sapato_*` | casca do pé e sola; só aparecem na corrida e na `death` | `Leg`, `Foot`, `ToeBase` | 742 |
| `chaves` | `chaves` | Props | `sec_chaves` | 1 249 |
| `cutelo` | `cutelo` | Props | `sec_arma` | 550 |
| `tampa` | `tampa` | Props | `sec_tampa` | 1 104 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 327 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são provisórios.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × saia | Tampa ao vestido | Cutelo à saia | Dedos da direita às chaves | Barra ao chão | Sola |
|---|---:|---:|---:|---:|---:|---:|
| parada | 11,8 (0 de 126) | 43 (meta 40) | 82 (meta 30) | 116 (meta 60) | 9 | 0,0 |
| passo de 290 | 9,9 (0 de 156) | 43 | 94 | 119 | 4 | -2,0 |
| corrida | 1,2 (0 de 163) | 68 | 94 | 147 | 4 | 9,8 |
| golpe (quadro 13) | 1,9 (0 de 167) | 296 | 240 | | 4 | 0,0 |
| corte (quadro 20) | 1,9 (0 de 168) | 12 | 200 | | 4 | 0,0 |
| alerta (cabeça a 40° para cada lado) | 11,8 | 43 | 82 | 116 | 9 | 0,0 |
| agachado | 1,3 (0 de 149) | | | | 4 | 0,0 |
| ajoelhado | 11,8 (0 de 105) | | | | -61 (não assentado) | |
| deitado (`death`) | 11,8 (0 de 134) | | | | não assentado | |

Leve: perna fora do pano 0, menos no agachado (3 de 22, 7 mm). A cabeça fica a 7 ou mais por dentro do véu em todas.
Dedos, da falange do meio para a ponta: na pega de -1,4 a 0,2 (a ponta do mínimo fica a 10); no cutelo de -1,2 a 2,7, e o indicador entra 4,7.

## Pesos e ossos extras
- Saia: `sec_saia_FE1/FD1/TE1/TD1` (pivô em z 760) e `…2` (z 440, filhos dos primeiros); mistura de 180 no meio e 200 dos lados.
  `SP.soltar` gira os painéis até a perna sair e `SP.pousar` encurta os de baixo até a barra pousar: no passo a escala vai a 0,90, no golpe a 0,63.
- `sec_chaves`: pivô em (-50, -271,5, 975), 15,7 à frente do pano (16,7 na leve). Pende a prumo.
- `sec_tampa`: palma esquerda, +Z ao longo da pega, face de fora em -Y. `sec_arma`: palma direita, fio em -Y; na parada o plano da lâmina fica a 30° do chão.
- `sec_veu`: filho de `Neck`. **Oriente-o pelo tronco** (`Spine2`), não pelo pescoço: a queda deita nas costas.
- Os doze aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado com o forro, ou material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `guiomar-nunes_mixamo.fbx`. As ações voltam sem pano, chaves nem tampa animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `guiomar-nunes.glb` ou `_leve.glb` (longe, muitos em cena).
- **No jogo:** velocidade própria, 0,7 m/s a andar e 1,9 m/s a correr. Mais depressa, a perna fura o pano.

## Desvios do design
- Pivô das chaves em y -271,5, não -225: a barriga dela chega a -241 e o pano fica à frente disso.
- Quadro 20: a face da tampa olha para (0,42, -0,76, 0,50). Deitada de todo, o antebraço esquerdo passava à frente dela.

## Limites conhecidos
- `acerto.py` (chamado no fim de `modelo.gerar`) fecha a boca: move 16 vértices na cheia e 8 na leve, no máximo 2,3 mm. UV, pesos e triângulos não mudam. As fotos (`preview`, `vistas`, `materiais.png`) são de antes.
- Em T-pose a mão esquerda está aberta e a ponta dos dedos atravessa a tampa: a pose de descanso não se vê no jogo.
- Cabeça a 40°: o alto da queda gira com a cabeça e, de um lado, a beira do véu entra no ombro. Vire menos a cabeça ou abra o `sec_veu`.
- De cima, por dentro da gola, do lado esquerdo, vê-se uma nesga do verso do pano: some com material de duas faces.
- Leve: sem fios nas chaves, cinco chaves na argola, frestas da tampa pintadas.

## Dúvidas para o Designer
- Nenhuma.
