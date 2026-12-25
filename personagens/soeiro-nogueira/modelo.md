# Soeiro Nogueira, "o Arreda": modelo

Capataz com um ombro só de couro, corda de puxar e vara de sinal. O corpo e a roupa estão em `pecas.py`; a capa, a almofada e a corda em
`capa.py`; as poses de prova em `pose.py`; a vara e o pano vêm de `props.py`. O resto vem de `../camponeses/comum/`.
Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/soeiro-nogueira/modelo.py                # cheia, leve, imagens, medidas e tamanho de jogo
... modelo.py cheia | leve                                   # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                           # refaz as imagens sem exportar
... modelo.py jogo                                           # só tamanho_jogo.png (precisa das duas versões já renderizadas)
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 965 (limite 18 000) | 10 738 | 2048, 65% ocupado | 0,66 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 988 (limite 5 000) | 3 217 | 512, 58% ocupado | 0,18 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: 445 kB. UV: 111 texels repetidos na cheia, 21 na leve. `_mixamo.fbx`: só os 52 ossos.
Altura do corpo 1,85 m; com o chapéu, 1,89.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe; pálpebras com malha a mais | os do corpo | 3 648 |
| `cabelo` | `cabelo`, `cabelo_mechas`, `barba`, `sobrancelha` | calotas sobre a pele, com a marca do chapéu; cabeça inteira, porque ele cai na `death` | `Head`; nuca, a pele | 803 |
| `tunica`, `gola` | `tunica_corpo`, `tunica_cintura`, `gola` | casca do tronco; franzido sobre o cinto; gola funda cosida à borda do decote | tronco; a gola tem um só peso por coluna | 1 787 |
|  | `tunica_barra_*`, `tunica_beira_*`, `tunica_avesso_*` | duas folhas com dez pregas, abertas 160 dos lados, com parede na barra e avesso | `Hips`, `UpLeg`, `sec_tunica_*` | 1 336 |
|  | `manga_*`, `manga_boca_*` | tubo folgado, costurado no ombro, punho enrolado uma vez | `Arm`, `ForeArm` | 1 316 |
| `cinto` | `cinto` | tira, nó de couro e duas pontas | `Hips` | 424 |
| `calca` | `calca_*` | casca folgada, com sobra sobre o cano | `Hips`, `UpLeg`, `Leg` | 894 |
| `botas` | `bota_*`, `bota_boca_*`, `tira_*` | casca do pé e da canela, sola, tiras com nó; cal pintada | `Leg`, `Foot`, `ToeBase` | 1 780 |
| `capa` | `capa`, `capa_beira`, `capa_avesso` | grade cortada, com três dobras, beira e avesso (ver abaixo) | `Spine2`, `RightShoulder`, `RightArm`, `sec_capa_*` | 1 934 |
| `capa` (almofada) | `almofada` | oval acolchoada, com calha para a vara e pesponto | os da capa | 336 |
| `corda` | `corda` | duas voltas torcidas e nó, assentes na calha | os do pano onde encosta | 948 |
| `chapeu` | `chapeu` | grade própria, corte em V a 12° | `sec_chapeu` | 1 102 |
| `vara`, `pano_de_sinal` | `vara`, `pano_de_sinal` | Props; as duas faces de cada tira afastadas 4,5 para não se furarem | `sec_arma`; `sec_pano_*` | 1 266 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 391 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. As cores e o relevo que saem do `modelo.py` são provisórios; os definitivos são os do `materiais.py` (`materiais.md`).

## Como a capa foi feita
Capa, almofada e corda são desenhadas **na pose parada, por cima da túnica já posta**, e levadas à T-pose pelo inverso da mistura dos ossos
(`capa.despor`). Por isso assentam ao milímetro na parada, e **na T-pose a capa parece uma asa levantada: é esperado**.
O couro tem espessura (4 mm na cheia), beirada virada e avesso próprio; a calha da corda está marcada na capa e na túnica.

## Poses testadas, versão cheia (mm; negativo = atravessa)
| Pose | Perna × túnica | Túnica × capa | Manga × capa | Vara à aba | Vara, à frente | Sola |
|---|---:|---:|---:|---:|---:|---:|
| parada | 4,8 (0 de 112) | 3,8 (0 de 354) | 6,1 (0 de 104) | 86 | 597 | 0,0 |
| passo | 3,4 (0 de 115) | 2,3 (0 de 345) | 6,7 (0 de 105) | 95 | 601 | -2,9 |
| golpe (quadro 19) | 3,0 (0 de 128) | -6,6 (9 de 387) | -48,7 (9 de 106) | 392 | 1421 | 0,0 |
| erguido (`order`) | 4,8 (0 de 112) | -8,9 (21 de 334) | -46,5 (13 de 45) | 206 | 280 | 0,0 |
| alerta (cabeça a 40° e 25°) | 4,8 (0 de 112) | 3,8 (0 de 354) | 6,1 (0 de 104) | 126 | 597 | 0,0 |
| braços erguidos | 21,3 (0 de 87) | -7,7 (11 de 325) | -44,4 (10 de 42) | 391 | 795 | 0,0 |
| ajoelhado | 3,7 (0 de 173) | 2,5 (0 de 346) | -34,1 (8 de 86) | 418 | 877 | — |
| agachado fundo | -18,4 (15 de 130) | -41,0 (22 de 338) | -47,9 (18 de 85) | 336 | 678 | 0,0 |
| deitado (giros fixos) | -46,6 (40 de 162) | -40,0 (25 de 335) | -39,6 (23 de 82) | 393 | 1032 | — |

Parada: vara na almofada a 0,0; mão direita à túnica 7,1; mão esquerda à corda 0,2; pano à aba 606; chapéu aos ombros 133.
Corda: o fundo fica 8,3 abaixo da flor do couro (mediana), dentro da calha; em nenhuma pose há vão entre ela e o pano.
Gola: cabeça a 40° para os dois lados e 25° para baixo sem fresta nem pele fora, nas duas versões.

## Pesos e ossos extras
- `sec_arma`: palma direita (s 680), +Z para o pano. `sec_pano_1` (filho dele) e `sec_pano_A/B`: as tiras a prumo. `sec_chapeu`: filho de `Head`.
- `sec_capa_F/T`: filhos de `Spine2`, abas da frente e de trás, só abaixo da corda. O alto da capa segue `Spine2` e `RightShoulder`; por fora do braço, `RightArm`.
- `sec_tunica_FE/FD/F/T/TT`: pivô em z 930 (`TT` em 775). `F` e `T` são as colunas do meio que faltavam: o pano cai entre as pernas.
  Parado, `FE` gira ~7° para acompanhar o pé esquerdo à frente. Assente com `comum/saia.py`; em agachamento fundo `FE` e `FD` precisam chegar a ~95°.
- Os doze aceitam giro, posição e escala.

## Mudança em `comum/`
`saia_perna.pesos` ganhou o parâmetro `centro` (padrão `None`): cria as colunas do meio, à frente e atrás. Serve aos quatro inimigos novos.
Com o padrão a saída é idêntica à anterior: conferido em 200 000 pontos com os parâmetros da Catarina e da Guiomar.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces (`doubleSided`).
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `soeiro-nogueira_mixamo.fbx`. As ações voltam sem pano nem vara animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `soeiro-nogueira.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- **Peso do braço na capa:** até ~55% por fora do ombro, e não 45%. Com menos, a manga furava o couro ao erguer o braço.
- **Corte da capa:** os lábios abrem na barra a 36° e 68° para a direita, onde a manga de facto sai na pose parada.
- **Vara:** o ombro medido ficou 10 mm mais à frente e 6 mais acima que o estimado; a vara subiu 52 pelo próprio eixo para o pé não passar de 600 à frente. Encosta na almofada em s ~1010, não 1050. A direção é a do design.
- **`erguido` (order):** palma direita em (-340, -240, 2000), e não (-260, -140, 1950): no ponto do design o braço torcia ~110° no ombro e arrastava a capa para cima da cabeça.
- **Nó da corda:** no peito, logo acima da mão esquerda, para se ver de frente.
- **Rosto:** o maxilar caído saiu dos alvos, porque abria a boca. Músculo 0,80 e peso 0,72 para chegar à largura de ombros pedida.

## Limites conhecidos
- **Braço acima da cabeça:** o couro sobe como uma asa e a manga sai por cima dele. No `order`, use `sec_capa_F/T` para o deixar cair.
- **Cintura** de ~330 mm, abaixo dos 350 a 370 pedidos. A túnica franzida por cima do cinto disfarça.
- **Golpe:** no vértice do corte da capa abre um furo de ~10 mm, por trás da vara. No passo de prova o pé da vara chega a 601 à frente.
- **Barra das costas:** a prega do meio cruza-se e mostra um risco do avesso no agachado e no deitado.
- Agachado fundo e deitado são poses de prova, com giros fixos e fora do jogo: a manga passa pela capa. Na `death`, assente as abas quadro a quadro.
- **Leve:** sem mechas; buço, pesponto e costuras pintados; uma tira por bota, em vez de duas; dedos com menos lados.
- O `forro` cobre T-pose, parada, passo e golpe. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- A mão direita da `order` pode ficar no ponto usado aqui, (-340, -240, 2000)? A ponta da vara sobe ~50 mm em relação ao planeado.
- O nó da corda pode ficar no peito, acima da mão, em vez de na frente do flanco, onde a mão o esconde?
