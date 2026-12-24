# Afonso Pires: modelo

Pastor, funda na mão. O que é dele está em `pecas.py` (corpo e roupa), `capa.py` (capa e capuz) e `pose.py`; gola, calça, mangas e sapatos vêm de
`../camponeses/comum/`. `comum/assento.py` (assenta uma camada de pano sob a outra, medindo em várias poses) nasceu com esta dupla.
Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/afonso-pires/modelo.py                   # cheia, leve, imagens e medidas (~30 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 966 (limite 18 000) | 10 566 | 2048, 29% ocupado | 0,60 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 992 (limite 5 000) | 3 202 | 512, 29% ocupado | 0,15 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. UV: 12 texels repetidos. `_mixamo.fbx`: só os 52 ossos.
O atlas ocupa pouco porque a capa e o avesso dela são duas ilhas grandes.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 654 |
| `cabelo` | `cabelo`, `cabelo_mechas`, `sobrancelha` | cabeça inteira: aparece todo quando o capuz cai | `Head` | 693 |
| `camisa` | `camisa_corpo`, `camisa_gola`, `camisa_fralda`, `fralda_avesso`, `manga_*`, `punho_*` | casca, grade e tubos costurados no ombro; sob a capa não existe | tronco, braços, `UpLeg` na fralda | 2 923 |
| `calca` | `calca_*` | tubo até z 380, metido nas faixas | `Hips`, `UpLeg`, `Leg` | 684 |
| `faixas_de_perna` | `faixa_*`, `faixa_pe_*` | espiral de sete voltas (cinco na leve) | `Leg`, `Foot` | 1 392 |
| `sapatos` | `sapato_*`, `tira_*` | casca do pé e sola | `Foot`, `ToeBase` | 920 |
| `cinto` | `cinto` | tira por baixo da capa | `Hips` | 288 |
| `chocalho`, `faca` | iguais | Props | `Hips` | 610 |
| `capa` | `capa`, `capa_beira`, `capa_avesso`, `botao`, `remendo`, `remendo_ponto` | grade única do pescoço à barra: pala, fenda do braço esquerdo, aba direita jogada para trás. O avesso tem a mesma malha e os mesmos pesos | `Spine2`, braços na pala, `sec_capa_*` | 3 098 |
| `capuz` | `capuz`, `capuz_beira`, `capuz_avesso` | arcos do rosto à nuca, saia deitada na capa | `sec_capuz`; base em `Neck` e `Spine2` | 1 228 |
| `bolsa` | `bolsa` | Props | `sec_bolsa` | 656 |
| | `correia` | fita do ombro direito à anca esquerda, por cima da capa (leve: 66) | os do pano debaixo | 324 |
| `funda`, `pedra_da_funda` | `funda`, `pedra` | Props | `sec_arma`, `sec_funda_*`, `sec_pedra` | 1 424 |
| (sem peça) | `forro` | versos que alguma pose mostra | os da peça de fora | 72 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cor e relevo do atlas são provisórios.

## Poses testadas (cheia, mm; negativo = atravessa)
| Pose | Perna × capa | Camisa × capa | Funda às pernas | Bolsa às pernas | Barra da capa | Sola |
|---|---:|---:|---:|---:|---:|---:|
| parada | 16,1 | -4,5 (3 de 204) | 175 | 44 | z 283 | -0,9 |
| passo | 4,7 | -13,3 (4 de 219) | 186 | 58 | z 248 | 0,7 |
| agachado | 6,4 | -13,5 (5 de 191) | 94 | 43 | z 91 | 0,0 |
| golpe (largada) | 21,3 | 0,5 | 731 | 51 | z 265 | -21,2 (ponta do pé) |
| erguido (volta da funda) | 17,2 | -1,3 (1 de 195) | 806 | 51 | z 253 | 0,0 |
| cabeça a 40° | 16,1 | -4,5 | 175 | 44 | z 283 | -0,9 |
| ajoelhado | -21,2 (8 de 141) | -12,3 | 189 | 37 | **z -131** | 19,0 |
| deitado (`death`) | -30,8 | -42,0 | | 44 | não assentada | não assentado |

Capa, avesso × frente: igual ou atrás em 99,5% dos pontos; o resto fica no alto dos ombros e não aparece nas imagens. Boca fechada nas duas versões.

## Pesos e ossos extras
- **Capa:** pende do `Spine2` até z 1060; dali a 940 passa aos `sec_capa_*1`, e de 720 a 560 aos `*2`. Parado, deixe-os a prumo e só empurre onde a perna encosta.
- **Pala:** sobre os braços leva o mesmo peso da manga, não os 25% do design: com menos, a camisa atravessava a capa.
- **`sec_capuz` copia o giro e a posição da `Head` inteiros**, em todo quadro; na `death`, gira 105° para trás e cai na nuca.
- `sec_bolsa`: a prumo. `sec_pedra` some com escala 0,001: conferido, os 12 ossos e a chave de escala voltam iguais do `.glb` e do `.fbx`.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `afonso-pires_mixamo.fbx`. As ações voltam sem pano animado: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `afonso-pires.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- Boca da bolsa em (258, -40, 900), não em x 210 a 225, z 950: ali ela entrava na capa e no cotovelo.
- Pala com o peso da manga sobre o braço (acima).

## Limites conhecidos
- Ajoelhado, a barra passa 131 mm do chão: é preciso dobrar os `sec_capa_*2` na animação.
- Leve: cinco voltas de faixa, sem tira no sapato nem ponto no remendo.
- O `forro` cobre as poses de prova. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- Nenhuma.
