# Sancha Rodrigues: modelo

Caçadora, arco na mão esquerda e aljava baixa à direita. O que é dela está em `pecas.py` (corpo, roupa, trança) e `pose.py`; gola, calça, mangas,
sapatos e folhas de pano vêm de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/sancha-rodrigues/modelo.py               # cheia, leve, imagens e medidas (~20 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 707 (limite 18 000) | 11 596 | 2048, 65% ocupado | 0,86 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 986 (limite 5 000) | 3 458 | 512, 55% ocupado | 0,20 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. UV: 194 texels repetidos. `_mixamo.fbx`: só os 52 ossos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 883 |
| `cabelo` | `cabelo`, `cabelo_solto`, `sobrancelha` | calota com risca ao meio, orelhas à mostra, fios soltos na têmpora | `Head` | 860 |
| `tranca` | `tranca`, `tranca_fio` | três cordas trançadas de verdade, 11 cruzes (6 na leve), atilho de linho | `sec_tranca1/2/3` | 1 734 |
| `pena_de_garca` | `pena` | Props | `sec_tranca3` | 198 |
| `calca` | `calca_*`, `calca_pe_*` | tubo justo; entra no sapato | `Hips`, `UpLeg`, `Leg`, `Foot` | 1 352 |
| `camisa` | `camisa_gola`, `camisa_nesga`, `punho_*` | gola, punhos e as nesgas que aparecem nas fendas | tronco, `ForeArm`, `UpLeg` | 736 |
| `tunica` | `tunica_corpo`, `tunica_fresta` | casca dos ombros ao cinto, segue de leve o busto e a cintura | corpo | 1 559 |
| | `tunica_frente*`, `tunica_tras*` | dois panos com quatro dobras cada, abertos dos lados de z 880 à barra; avesso com a mesma malha e os mesmos pesos | `Hips`, `UpLeg`, `sec_saia_*` | 1 493 |
| | `manga_*`, `manga_boca_*`, `fio_manga` | tubos largos costurados no ombro; a esquerda atada por três voltas de fio | `Arm`, `ForeArm` | 1 402 |
| | `remendo_*` | cotovelo direito (o próprio pano, 3 mm para fora) e coxa esquerda | os do pano | 228 |
| | `tira_antebraco` | tira de couro no antebraço da corda | `ForeArm` | 72 |
| `sapatos` | `sapato_*`, `tira_*` | casca do pé e sola | `Foot`, `ToeBase` | 918 |
| `cinto` | `cinto` | tira frouxa, mais baixa à direita, nó e ponta de 120 | `Hips`, `Spine`; ponta com a túnica | 456 |
| `aljava` | `aljava` | Props | `sec_aljava` | 844 |
| `arco` | `arco`, `corda` | Props | `sec_arco`, `sec_arco_cima/baixo`, `sec_corda` | 1 082 |
| `flecha_da_mao` | `flecha` | Props | `sec_arma` | 138 |
| (sem peça) | `forro` | versos que alguma pose mostra | os da peça de fora | 752 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo finais: `materiais.md`.

## Poses testadas (cheia, mm; negativo = atravessa)
| Pose | Perna × túnica | Corda ao antebraço | Corda ao rosto | Arco ao corpo | Mão direita ao pano | Sola |
|---|---:|---:|---:|---:|---:|---:|
| parada | 3,2 (0 de 217) | 71 | 470 | 92 | 57 | -3,3 |
| passo | 5,2 | 86 | 513 | **0,0** | 118 | 9,4 |
| tiro (puxada cheia) | -6,9 (4 de 219) | 142 | 83 | 144 | 21 | 0,0 |
| agachado | -11,5 (14 de 251) | 90 | 526 | 54 | 201 | 0,0 |
| ajoelhado | -10,7 (8 de 190) | 70 | 509 | 127 | 318 | 31,9 |
| cabeça a 40° | 3,2 | 71 | 453 | 92 | 57 | -3,3 |
| deitado (`death`) | -10,4 (10 de 227) | | | | | não assentado |

"Perna" é a do corpo inteiro, que não existe sob o pano; a calça foi recolhida para não furar a túnica nessas poses. Resta, na leve agachada,
um ponto do joelho esquerdo junto à barra. Túnica, avesso × frente: até -1,6 mm na cheia. Boca fechada nas duas versões.

## Pesos e ossos extras
- **Túnica:** do quadril até z 985; daí a 820 passa às coxas (80% na frente, 50% atrás) e o resto aos `sec_saia_FE1/FD1/T1`. Parada, a frente direita gira 6 a 11° para fora por causa do joelho dobrado.
- **Trança:** solta a prumo nas costas; com o tronco curvado, deite-a nas costas. A pena vai com o terceiro osso.
- **Arco:** `props.matrizes_do_arco(puxada, base)` dá os quatro ossos em qualquer puxada. `sec_arma` é filho da mão direita: grave a flecha **depois** do braço.
- Flecha escondida com escala 0,001 em `sec_arma`: conferido, os 12 ossos e a chave voltam iguais do `.glb` e do `.fbx`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). O material é de duas faces: ligue duas faces também na engine.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `sancha-rodrigues_mixamo.fbx`. As ações voltam sem pano, trança nem arco animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `sancha-rodrigues.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- Rosto e corpo com alvos próprios em `pecas.py` (`ALVOS`, `MACROS`), por cima dos do design: com os dele ela lia andrógina.
- A malha da trança começa em z 1584, dentro do cabelo; o osso continua em (0, 95, 1550).
- Dois fios soltos em cada têmpora e nenhum na nuca, onde pareciam riscos no pescoço.
- No `_mixamo.fbx` a flecha continua na mão direita: tirá-la pede mudar `comum/montar.py`, usado pelos dez.

## Limites conhecidos
- No passo, a ponta de baixo do arco encosta na túnica: afaste a mão ~30 mm. Nos braços erguidos a corda toca a manga.
- Leve: sem tira no sapato nem ponto nos remendos; pálpebra mais fechada.
- O `forro` cobre as poses de prova. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- Nenhuma.
