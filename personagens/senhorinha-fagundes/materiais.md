# Senhorinha Fagundes: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, UV, ossos e pesos dos `.glb` comparados com os do modelo aprovado: diferença 0.
Fotos em `materiais.png` (a primeira faixa é o antes e depois a 52°); os 64 px, ao lado da Guiomar, da Maria e do Egas, em `tamanho_jogo.png`. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `palha` | lenço e beira | lã grossa em sarja, fio fiado à mão; tinta cheia no fundo da dobra, comida no alto dela, no ombro da vara e na aresta; beira virada e cosida; suja na ponta das costas, na nuca e junto do cinto | fio de 2,9 mm; beira de 12 | 0,91 / 0,95 / 0,97 | #CBAB71 |
| `azul__lista` (dentro de `palha`) | lista do lenço | a mesma trama; na cheia a beira treme meio milímetro, na leve corre lisa | 24 mm, a 18 da beira | igual | #465776 (base) |
| `palha__avesso` | avesso do lenço | a mesma lã, na sombra | igual | 0,93 / 0,95 / 0,97 | #856B40 |
| `azul` | corpete, saia, mangas, rolos | sarja lavada: alto do fio em cinza, malhas de anil, costuras com pesponto | fio de 2,0 mm | 0,89 / 0,92 / 0,95 | #606B7A |
| `azul__avesso` | avesso da saia, meias | igual, na sombra | igual | 0,91 / 0,93 / 0,95 | #363D48 |
| `branco` | touca, fita, gola | linho com nós de fio, amassado, vinco do ferro de pedra, suor na testa e na nuca | fio de 1,5 mm | 0,86 / 0,88 / 0,90 | #CEC6B0 |
| `encerado` | bolsa | **couro** escuro: poro, vincos, quina raspada, lustro onde a palma pousa, pesponto claro | poro de 2,1 mm; ponto de 6 | 0,40 / 0,47 / 0,58 | #442C1E |
| `couro` | cinto, tamancos | risco do vazador nas beiras e vincos no cinto; bico raspado, mais no pé direito; três cravos por lado | grão de 0,6 mm | 0,45 / 0,58 / 0,84 | #593F2C |
| `zambujeiro__sola` | sola | veio ao comprido, quina clara, lama no canto | veio de ~5 mm | 0,58 / 0,84 / 0,94 | #846E53 |
| `zambujeiro` | haste | nós com olho, casca nos vales; nas duas pegas, polida, mais clara e quase sem relevo | veio de ~5 mm | 0,28 / 0,69 / 0,80 | #755536 |
| `ferro` | pazinha, ponteira | batido; ferrugem seca sem metal, terra seca em cima, gume e ponta limpos e riscados da pedra | batida de 12 mm | 0,44 / 0,83 / 0,95 (metal de 0 a 0,96) | #61524B |
| `pele`, `olhos` | rosto, mãos | rugas da testa, da boca e dos olhos, manchas de sol, veias do antebraço | poro de ~3 mm | 0,60; 0,26 | #AA8066 |
| `cabelo` | testa, têmporas, sobrancelha | fios da testa para dentro da touca | fio de 1,5 mm | 0,65 / 0,72 / 0,73 | #9A9287 |

**Saia:** o desbote só pega em pedaços da crista, onde a perna, a mão e as outras pregas batem, com riscos de água a prumo e uma marca de água seca. A lama é uma crosta estalada
de 10 a 60 mm, de beira nítida, com lascas caídas, um halo de pó até ~100 e salpicos soltos.

**Emendas do corpete:** as duas malhas leem o desenho só da posição, e na costura recebem a mesma oclusão. O fio, que segue a UV, apaga-se nos últimos 5 mm de cada corte.

## Leitura a 52° (render, luz do `modelo.py`)
| | Luminância mediana, antes e depois | Matiz p10 a p90 | Saturação mediana, antes e depois |
|---|---|---|---|
| Azul, cheia | 0,108 → **0,114** | 216° a 222° | 0,22 → 0,21 |
| Azul, leve | 0,106 → **0,113** | 216° a 222° | 0,23 → 0,21 |
| Açafrão, cheia | 0,367 → **0,360** | 36° a 39° | 0,38 → **0,43** |
| Açafrão, leve | 0,343 → **0,341** | 35° a 39° | 0,38 → **0,43** |
| Touca, cheia | 0,587 → **0,597** | | |

O lenço tem três vezes a luminância da saia, e a touca cinco. Nenhum ponto entre 140° e 195° (verde-água).

## Diferenças do design
- **Lenço #D3AF6A**, crista #E0C893, vale #8E6632 (design #CDB27A, #DDC696, #8A733F): pedido de açafrão; o da palha lia-se creme. Mais cheio, com a mesma claridade.
- **Lista #465776** (design #56637A): mais funda do que a saia, para se ler a 1 px.
- **Bolsa de couro** e não de pano encerado, rugosidade 0,47 e não 0,34: pedido do Diretor. A chave continua `encerado`.
- **Fio do lenço de 2,9** e não 2,2: abaixo disso a trama não cabe no ponto do atlas.
- **Haste** um tom mais clara (#66492F, design #5C4733), para se separar da saia.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto fino. A lista é medida até à beira de verdade do pano, e não pelos vértices: era isso que a serrilhava.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---:|---:|
| `senhorinha-fagundes.glb` | 2067 | 3815 |
| `senhorinha-fagundes.fbx` | 8847 | 3914 |
| `senhorinha-fagundes_mixamo.fbx` | 8833 | 3900 |
| `senhorinha-fagundes_leve.glb` | 440 | 497 |
| `senhorinha-fagundes_leve.fbx` | 849 | 541 |

Ainda sem as ações. Na leve sobram ~700 KB para elas até ao teto de 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    senhorinha-fagundes cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  senhorinha-fagundes cheia   # grava as imagens
python3 personagens/camponeses/comum/materiais.py aplicar senhorinha-fagundes cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. As cores estão em `ACAFRAO`, `AZUL`, `LISTA_COR`, `LINHO`, `COURO` e `CORES_PROP`, no `materiais.py` daqui. O `modelo.py` regrava
os arquivos e as imagens com o atlas provisório: depois dele, rode `aplicar`. No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem tudo do `.glb`.

## Limites
- **Leve, fundo do V:** o corpete e o franzido da cintura encostam sem casar vértice a vértice, e muito de perto vê-se um fio escuro de décimos de milímetro. É da malha; a pintura
  só escurece o canto à volta. Na cheia não se vê.
- **Leve, saia:** numa prega da frente a sombra acaba num degrau reto a ~420 do chão. Não está na textura.
- **Leve, lista junto do cinto:** à esquerda, onde o pano se aperta, a lista desfoca. **Leve, ferrugem:** é uma mancha.
- **Antebraços:** a torção da malha mostra facetas junto do punho, mais na leve.
- **Marca da sola:** no modelo, `zambujeiro__sola` apanha também faces do calcanhar de couro; a pintura decide pela altura (20 mm), não pela marca.
- **Rosto** simples, com a sobrancelha clara um pouco recortada.
- **T-pose e braços erguidos:** a lista é medida com o pano na pose parada. Com os braços abertos, a do lado esquerdo do peito alarga e fica de beira torta (`tpose.png`).
- **Pose deitada:** uma ponta azul do corpete fura o lenço junto da nuca (`rig_teste.png`). É da malha ou do peso, não da pintura.
- Os `.fbx` não foram comparados vértice a vértice com os anteriores; os `.glb`, sim.
