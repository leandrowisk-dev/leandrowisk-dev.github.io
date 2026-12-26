# Marinha Carreira: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, normais, UV, ossos e pesos dos `.glb` comparados com os do modelo aceite: diferença 0.
Fotos em `materiais.png` (as duas primeiras faixas são o antes e depois a 42°); ao lado da Maria, da Guiomar, do Martim e da Senhorinha em `tamanho_jogo.png`. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `capinha` | capinha, beira, pontas, nós | lã pisada: pelo curto e borboto, com a sarja quase afogada; tinta funda no vale da dobra, lavada no ombro; beira virada com pesponto; pó nas pontas | fio de 1,8 mm; beira de 11 | 0,93 / 0,96 / 0,98 | #9E6747; nós #BB8761 |
| `capinha__avesso` | avesso | a mesma lã, na sombra | igual | 0,94 / 0,96 / 0,98 | #6A432C |
| `saia` | saia, corpete, cinta | burel mesclado, tinta comida na crista das pregas, malhas puxadas, bainha com ponto | fio de 3,0 mm | 0,94 / 0,96 / 0,98 | #604F3E; corpete #4E3F31 |
| `calca` | calça | lã em sarja, rugas pintadas, joelho gasto até à cor do linho | fio de 2,0 mm | 0,93 / 0,95 / 0,97 | #837664 |
| `linho` | mangas, gola, cordões, ataduras, fio da trança | linho com nós de fio, amassado; suor na gola, punho sujo | fio de 1,4 mm | 0,89 / 0,91 / 0,94 | mangas #AEA185; ataduras #A09074 |
| `couro` | sapatos | couro velho: vinco onde o pé dobra, bico raspado, pó por cima | manchas de 10 a 30 mm | 0,53 / 0,71 / 0,98 | #6D5944 |
| `couro__correia` | correia, tampas do canudo | mais liso, beira raspada, lustro onde a mão agarra | igual | 0,55 / 0,64 / 0,75 | #5D4432 |
| `cana` | canudo, alfinete | fibra ao comprido, nós marcados, polida ao meio | fibra de ~2 mm | 0,48 / 0,60 / 0,81 | #A48C5B |
| `ferro` | lâmina da faca | pele escura da forja e ferrugem castanha sem metal; gume limpo, riscado da pedra | risco de décimos de mm | 0,41 / 0,55 / 0,82 (metal de 0 a 0,96) | #654E45 (com o punho) |
| `pele`, `olhos` | rosto, mãos | sol no nariz e nas maçãs, sem o vermelho; pó nas mãos | poro de ~3 mm | 0,61; 0,26 | #916850 |
| `cabelo` | cabelo, trança, sobrancelha | fios puxados para a nuca; madeixas na trança | fio de 1,5 mm | 0,67 / 0,72 / 0,75 | #573E2B |

**Pó da estrada:** barra da saia, ataduras, bico e sola dos sapatos, pontas e nós da capinha, em degradê. Assenta na crista e falha no fundo da dobra. O da capinha é mais avermelhado do que o resto:
a máscara multiplica a cor, e um pó bege saía verde no tom palha e azul no cinza.

## Leitura a 42° (render, luz do `modelo.py`; frente, lado e costas juntos)
| | Luminância mediana, cheia | Luminância mediana, leve | Croma (máx − mín), cheia |
|---|---|---|---|
| Capinha | 0,161 → **0,152** | 0,157 → **0,150** | 0,22 → **0,25** |
| Pontas e nós | 0,157 → **0,188** | 0,146 → **0,199** | 0,16 → **0,22** |
| Saia | 0,086 → **0,072** | 0,087 → **0,074** | 0,08 |
| Sapatos | 0,120 → **0,110** | 0,118 → **0,112** | 0,11 → 0,10 |
| Calça | 0,110 → **0,134** | 0,111 → **0,136** | 0,06 |
| Ataduras | 0,133 → **0,194** | (pintadas na calça) | 0,06 → 0,09 |
| Mangas | 0,279 → **0,250** | 0,281 → **0,255** | 0,12 → 0,13 |
| Pele | 0,152 → **0,164** | 0,149 → **0,162** | 0,22 → **0,19** |

A calça tinha 1,3 vezes a luminância da saia e tem 1,9; os sapatos, que eram mais claros do que a calça, ficam no meio. A capinha tem três vezes o croma da saia.
Nenhum ponto da faca chega ao branco nas três vistas do jogo.

## Diferenças do design
- **Capinha com menos azul** (×0,95, ×0,91, ×0,78 sobre `#B5795A`): com a luz quente o tom do design saía salmão.
- **Saia mais funda** (entre a base e o vale) e **calça mais clara** (entre a base e a crista): é o que as separa.
- **Ferrugem castanha**, sem vermelho, para não parecer sangue.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto fino. As ataduras, os nós da cana, as rugas da calça e as madeixas da trança saíram da malha e estão pintados, com traço de 5 mm para cima.

## Tingir
As máscaras não mudaram (byte a byte): vermelho = capinha, verde = saia, azul = cabelo, branco = fio da trança. Para ver um conjunto:
```
python3 personagens/marinha-carreira/materiais.py variar cheia palha cinza quase_preto ferrugem saida.jpg
```
Vistos três conjuntos na cheia e um na leve. No palha não há verde-água. No **cinza** a capinha tem saturação de só 0,07 a 0,08, mas lê-se azulada ao pé da saia ferrugem, e o pó das pontas puxa um pouco a verde.

## Tamanhos (bytes)
| Arquivo | Antes | Agora |
|---|---:|---:|
| `marinha-carreira.glb` | 2 328 736 | 4 170 072 |
| `marinha-carreira.fbx` | 9 592 828 | 4 227 868 |
| `marinha-carreira_mixamo.fbx` | 9 570 156 | 4 205 260 |
| `marinha-carreira_leve.glb` | 462 928 | **525 540** (tecto: 550 000) |
| `marinha-carreira_leve.fbx` | 926 156 | 549 228 |

Ainda sem as ações.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/marinha-carreira/materiais.py base cheia                       # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  marinha-carreira cheia   # grava as imagens
python3 personagens/camponeses/comum/materiais.py aplicar marinha-carreira cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
```
O mesmo com `leve`. A `base` corre pelo arquivo **dela** e não pelo comum: a correia e o canudo não têm grupos de vértices, e o comum para aí. `MAT_TRABALHO` muda a pasta de trabalho.
As cores vêm do `design.json`; os desvios estão em `BARRO`, `_po_barro`, `_burel_saia` e `calca`. A compressão da leve está em `QUALI`.
O `modelo.py` regrava os arquivos e as imagens com o atlas provisório: depois dele, rode `aplicar`.

## Limites
- **Faca:** vista de trás e de perto, com a luz a bater de chapa, o gume ainda fica quase branco.
- **Leve, saia:** numa prega da frente há uma sombra de beira reta. Já lá estava no modelo aceite.
- **Leve, olhos e boca:** a malha é de poucos triângulos e de perto lê-se dura; os olhos ficam escuros.
- **Leve, trança:** de perto é um tubo com madeixas pintadas; a espinha só se lê ao longe.
- **Capinha, lado esquerdo do peito:** de perto vê-se um retângulo mais escuro junto à beira. Aparece no mesmo sítio com o atlas provisório: vem da luz numa face da malha, não da pintura.
- **Cabelo** castanho claro ao sol, porque a luz do render o clareia; no mapa é #573E2B.
- **`rig_teste.png` e `silhueta.png`** são do modelo aceite, com a pintura provisória.
- Os `.fbx` não foram comparados vértice a vértice com os anteriores; os `.glb`, sim. Nada foi visto no Godot, com mipmaps ou em movimento.
