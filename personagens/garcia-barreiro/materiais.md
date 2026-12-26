# Garcia Barreiro: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Na entrega da pintura, malha, normais, UV, triângulos, ossos e pesos dos `.glb` e dos três `.fbx` deram diferença 0 para o modelo aprovado. Depois disso só mudou a UV do fundo do fundilho (`acerto_uv.py`), que passou
para a área escura dele, com a máscara da calça; as imagens são as mesmas.
Fotos em `materiais.png` (primeira faixa, antes e depois a 42°; segunda, quatro variações); ao lado do Soeiro, do Egas e do Brás em `tamanho_jogo.png`. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `gibao` | tronco, barra, gola, mangas | linho; costura escura e estreita **na cor**, no vale da malha, com o ponto à vista e o pano franzido em volta; enchimento encaroçado; almofada gasta no alto; encardido na gola, nos punhos e no sovaco; barro seco até ~120 da barra; dois remendos de burel cosidos | fio de 1,6 mm; costuras a cada ~42 mm | 0,90 / 0,93 / 0,96 | #9A8A71 |
| `gibao__avesso` | verso do gibão e das bocas | o mesmo linho, na sombra, com lama em baixo | igual | 0,94 / 0,96 / 0,98 | #4E4536 |
| `faixa` | faixa, nó, pontas | lã em sarja, vinho desbotado no ombro e no meio, dobras ao comprido; ourela crua com pesponto | fio de 2,1 mm | 0,92 / 0,95 / 0,97 | #613335 |
| `ferro` (gorro) | gorro | pancadas largas de martelo, cada uma com o seu tom; quatro mossas com beira clara e fundo escuro; ferrugem em línguas na borda e no fundo das mossas, **sem metal** | pancada de ~25 mm | 0,56 / 0,75 / 0,93; metal 0,92 no ferro, 0 na ferrugem | #62554F |
| `ferro` (chuço) | folha e alvado | forja escura, fio e bico puxados à pedra; alvado picado | martelado de 11 mm | 0,27 no fio, ~0,50 na folha; metal 0,95 | |
| `freixo` | haste | veio ao comprido; cinzento de tempo, mel e liso nas três pegas, sebo à beira delas, dois anéis queimados | | 0,37 / 0,69 / 0,81 | #7C674E |
| `linho` | touca, atilho, gola de dentro, laços | fio fino, franzido na nuca, suor na testa | fio de 1,4 mm | 0,87 / 0,89 / 0,91 | #9B8D73 |
| `burel` | calça, remendos | lã cardada, joelho gasto com barro, canela mais escura | fio de 2,8 mm | 0,93 / 0,95 / 0,97 | #5D5246 |
| `couro` | sapatos | couro velho com pó de barro por cima | manchas de ~25 mm | 0,58 / 0,89 / 0,95 | #81674E |
| `pele`, `olhos` | rosto, mãos | barba de três dias como sombra lisa, sem relevo; pescoço queimado; barro seco nas mãos | | 0,61; 0,26 | #976E55 |
| `cabelo` | sobrancelha | fio castanho | | 0,70 | #463225 |

## Leitura (luminância linear mediana do mapa de cor, provisória e final)
| | Cheia | Leve |
|---|---|---|
| Gibão | 0,315 → **0,262** | 0,307 → **0,268** |
| Linho da touca | 0,386 → **0,273** | 0,408 → **0,273** |
| Pele | 0,196 → **0,183** | 0,195 → **0,182** |
| Freixo | 0,167 → **0,146** | 0,164 → **0,141** |
| Ferro (gorro e chuço) | 0,134 → **0,103** | 0,141 → **0,117** |
| Calça | 0,086 → **0,089** | 0,086 → **0,086** |
| Faixa | 0,112 → **0,052** | 0,113 → **0,055** |

O gibão continua a ser a massa clara: três vezes a calça e cinco vezes a faixa. A faixa tem metade da claridade que tinha e menos azul: por isso deixou de ler-se rosada.

## Variações: é uma MÁSCARA
Cada versão tem uma imagem à parte, na mesma UV: `garcia-barreiro_leve_mascara.png` (512) e `garcia-barreiro_mascara.png` (2048).

**Quatro peças em três canais:** o ferro do gorro está onde vermelho e verde são iguais e acesos ao mesmo tempo.
```
k = min(R, G)     gibão = R - k     calça = G - k     touca e atilho = B     ferro do gorro = k
cor final = cor × produto de (1 + peso × (fator - 1)), canal a canal, em valores LINEARES
```
| Peça | Fatores lineares (R, G, B) | Cor a que chega |
|---|---|---|
| Gibão | cru 1, 1, 1 · ferrugem 0,56, 0,38, 0,33 · castanho 0,37, 0,30, 0,25 · cinza 0,59, 0,67, 0,86 | #B0A186 · #87674F · #705C45 · #8A867D |
| Calça | burel 1, 1, 1 · ruiva 1,04, 0,77, 0,69 · cinza-clara 1,76, 1,90, 2,02 | #5F5447 · #614A3B · #7C7264 |
| Touca | crua 1, 1, 1 · castanha 0,48, 0,34, 0,24 · cinza 0,53, 0,56, 0,67 | #C2B8A0 · #8B7152 · #928E85 |
| Ferro do gorro | limpo 1, 1, 1 · velho 0,60, 0,55, 0,50 | #6F6C66 · #575149 |

**66 figuras:** 4 × 3 × 3 × 2 = 72, menos touca castanha com gibão castanho. A que mais separa dois lado a lado é o gibão; depois a calça e o ferro. A touca quase só se vê de lado e de costas.
Ficam fora da máscara: faixa e ourela, chuço, pele, remendos, laços, gola de dentro, sapatos, barro e ferrugem. O peso desce sozinho onde há barro ou gasto. Corri as 72 combinações nas duas versões: nenhuma dá verde-água.

Mapa já tingido, para trocar a textura (precisa dos mapas na pasta de trabalho):
```
python3 personagens/garcia-barreiro/materiais.py variar leve ferrugem cinza_clara crua velho saida.jpg
```
A máscara importa-se como dado, sem compressão com perdas. O shader do Godot está em `../bras-carvalhal/materiais.md`; aqui acrescenta-se a conta do `k`. **Não foi testado no Godot.**

## Diferenças do design
| | Design | Agora | Porquê |
|---|---|---|---|
| Faixa | #8B5560 | #5E2D31, gasta até #714B47 | com a luz do estúdio lia-se rosada; ao lado do Egas é o mesmo vinho, mais velho |
| Gibão | #B7A784 | #B0A186 | menos amarelo |
| Ferro do gorro | rugosidade 0,55 | 0,56 a 0,75 | a 0,55 parecia cromado |
| Costura | #7A6B4E | #64543D, estreita | larga, lia-se tecido às riscas |

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto, com costura mais larga e mais clara, laços de tinta e fio do chuço que ocupa um ponto inteiro. A sobrancelha é uma sombra larga na testa que une os bocados da malha.

## Tamanhos (bytes)
Com a pintura final e as sete ações:

| Arquivo | Bytes |
|---|---:|
| `garcia-barreiro.glb` | 4 553 892 |
| `garcia-barreiro.fbx` | 7 388 508 |
| `garcia-barreiro_mixamo.fbx` (sem ações) | 4 101 180 |
| `garcia-barreiro_leve.glb` | **830 496** |
| `garcia-barreiro_leve.fbx` | 3 806 012 |
| `garcia-barreiro_mascara.png` | 139 801 |
| `garcia-barreiro_leve_mascara.png` | 22 168 |

A leve sem as ações tinha 486 860. Sobram ~370 KB até 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    garcia-barreiro leve    # campos por ponto e oclusão (uma vez por malha, ~10 min)
python3 personagens/camponeses/comum/materiais.py pintar  garcia-barreiro leve    # com `rapido` no fim, prova sem superamostra
python3 personagens/camponeses/comum/materiais.py aplicar garcia-barreiro leve    # .glb, .fbx e, na cheia, _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/garcia-barreiro/materiais.py  mascara leve                    # depois de `pintar`, sem `rapido`
```
O mesmo com `cheia` (a base dela ocupa ~1 GB). As cores estão em `GIBAO`, `FAIXA`, `LINHO`, `BUREL`, `REMENDO`, `COURO` e `FERRO`; as variações, em `ALVOS`; a compressão da leve, em `QUALI`.
O `modelo.py` regrava os arquivos e as imagens com o atlas provisório: depois dele, rode `aplicar` e, para as ações e a UV do fundilho, o `exportar` do `animacao.py`.

## Limites
Da malha (não mudei):
- **Leve, olhos:** o globo está recuado e a pálpebra abre em bicos; muito de perto vê-se uma orla escura no canto. No tamanho do jogo não se vê.
- **Leve, sobrancelha:** a malha dela entra na testa aos bocados. A cor disfarça; de perto lê-se como sombra, não como pelo.
- **Leve, ombro direito:** a faixa levanta uma aba no alto do ombro.

Da pintura:
- **Leve, gibão:** muito de perto as almofadas leem-se um pouco como riscas pintadas, porque a malha dela não tem canais.
- **Leve, remendos:** manchas escuras sem ponto à vista.
- **Barba por fazer:** muito discreta; na leve quase não se vê.
- **`silhueta.png`** é a do modelo aprovado: a forma não mudou.
- As sete ações foram vistas em three.js, com mipmaps. As variações de cor em movimento e o Godot, não.
