# Elvira Moreiras: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal, sempre 0).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, normais, UV, triângulos, ossos e pesos dos `.glb` e dos três `.fbx` comparados com os do modelo aprovado: diferença 0.
Fotos em `materiais.png` (primeira faixa, antes e depois a 42°; as três seguintes, quatro variações); ao lado da Maria, da Guiomar e da Senhorinha em `tamanho_jogo.png`. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `saia` | saia, corpete, viés da cava | lã em sarja, fio irregular; prega pintada com crista, encosta de luz e fundo estreito; gasta onde se senta; bainha com ponto; pó e terra na barra | fio de 2,3 mm | 0,91 / 0,94 / 0,96 | #735B3E; o corpete é mais fundo |
| `saia__avesso` | avesso da saia | a mesma lã, na sombra | igual | 0,93 / 0,95 / 0,96 | #4E3C27 |
| `avental` | avental, fita | linho com nós de fio, vinco de dobrado em quatro, mancha da mão molhada, bainha puída com terra | fio de 1,9 mm | 0,85 / 0,87 / 0,92 | #B7AA89 |
| `avental__palha`, `avental__castanho` | barras de tear | trama batida, canelada ao través, com fiadas de picadas; beira fio a fio | canelado de 3,4 mm | 0,85 / 0,87 / 0,89 | #BA9B64, #74543A |
| `linho` | rodilha, camisa, gola, meias | rodilha de cordões torcidos com sulco fundo; camisa amassada, encardida no cotovelo e na gola | fio de 1,7 mm | 0,88 / 0,91 / 0,94 | #AFA48A |
| `lenco__fundo` | fundo da rodilha | sem luz | liso | 0,95 | #1C150F |
| `lenco` | lenço, nó, ponta | lã fina cor de tijolo, dobras que saem do nó, ourela crua com pesponto | fio de 1,9 mm | 0,88 / 0,90 / 0,92 | #7F4632 |
| `giesta` | molho e atado da vassoura | hastes ao comprido, ramos claros e escuros, pontas gastas, dois atilhos cosidos, vime claro | haste de ~2,7 mm | 0,75 / 0,79 / 0,84 | #594627 |
| `madeira` | cabo | pau descascado, nós aparados; liso nas pegas, sebo à beira delas | veio ao comprido | 0,34 / 0,50 / 0,68 | #9B7F58 |
| `couro` | sapatos | couro velho, bico raspado, pó por cima | manchas de ~25 mm | 0,58 / 0,77 / 0,84 | #715E46 |
| `pele`, `olhos` | rosto, mãos | rugas da testa e do canto do olho; mãos um pouco vermelhas da água | | 0,60; 0,26 | #AE8269 |
| `cabelo` | cabelo, sobrancelha | fio castanho com brancos; a raiz continua pintada na testa | fio de 1,5 mm | 0,65 / 0,72 / 0,73 | #5D4735 |

## Leitura (luminância linear mediana do mapa de cor, provisória e final)
| | Cheia | Leve |
|---|---|---|
| Saia | 0,111 → **0,145** | 0,107 → **0,142** |
| Corpete | 0,125 → **0,093** | 0,124 → **0,094** |
| Avental | 0,396 → **0,406** | 0,396 → **0,417** |
| Lenço | 0,163 → **0,091** | 0,172 → **0,094** |
| Rodilha | 0,379 → **0,377** | 0,416 → **0,495** |
| Fundo da rodilha | 0,030 → **0,008** | 0,027 → **0,009** |
| Molho da vassoura | 0,068 → **0,067** | 0,114 → **0,163** |

O lenço tinha quase a claridade da pele (0,21) e tem agora menos de metade: lê-se pano. A saia era igual ao corpete e é uma vez e meia mais clara.
Visto também a 11 mm por píxel, nas três vistas, com as três vizinhas: anel, avental com barras e vassoura leem-se todos.

## Variações: é uma MÁSCARA
A UV do modelo aprovado não mudou, por isso as peças não estão juntas em retângulos do atlas. Cada versão tem uma imagem à parte, na mesma UV:
`elvira-moreiras_leve_mascara.png` (512) e `elvira-moreiras_mascara.png` (2048).

**Quatro peças em três canais:** o cabelo está onde vermelho e verde são iguais e acesos ao mesmo tempo.
```
k = min(R, G)     saia = R - k     lenço = G - k     riscas = B     cabelo = k
cor final = cor × produto de (1 + peso × (fator - 1)), canal a canal, em valores LINEARES
```
| Peça | Fatores lineares (R, G, B) | Cor a que chega |
|---|---|---|
| Saia e corpete | castanho 1, 1, 1 · ferrugem 1,07, 0,65, 0,65 · cinza 0,67, 0,98, 1,70 | #866A47 · #8A5639 · #6F695C |
| Lenço | ferrugem 1, 1, 1 · cru 1,42, 4,34, 5,82 · palha 1,67, 3,67, 3,08 | #96523A · #B0A388 · #BD9765 |
| Riscas | palha e castanho 1, 1, 1 · ferrugem 0,91, 0,52, 0,51 · cinza 0,59, 0,80, 1,69 | #C4A469 · #BC7A4C · #9A9486 (a risca clara) |
| Cabelo | a embranquecer 1, 1, 1 · castanho escuro 0,60, 0,61, 0,62 · grisalho 2,36, 3,33, 3,97 | #5F4835 · #4A3829 · #8E8069 |

**Os fatores do `design.md` já não servem:** as cores de base mudaram e, com eles, o lenço cru saía verde-água nas beiras. Use estes. O peso desce sozinho na ourela crua, no pó e na raiz do cabelo.
Regra do design que continua: saia e lenço nunca ambos ferrugem. Ficam 8 × 3 × 3 = 72 figuras.

Mapa já tingido, para trocar a textura (precisa dos mapas na pasta de trabalho):
```
python3 personagens/elvira-moreiras/materiais.py variar leve cinza palha cinza grisalho saida.jpg
```
A máscara importa-se como dado, sem compressão com perdas. O shader do Godot está em `../bras-carvalhal/materiais.md`; aqui acrescenta-se a conta do `k`. **Não foi testado no Godot.**

## Diferenças do design
| | Design | Agora | Porquê |
|---|---|---|---|
| Lenço | #A8705A | #96523A | tinha o tom da pele |
| Saia | #7B6048 | #866A47 | de costas confundia-se com a Guiomar |
| Corpete | igual à saia | #6A5139 | ombros escuros debaixo do anel claro |
| Cabelo | #7A6A5A | #5F4835 com fios claros | lia-se cinzento, como barro |
| Vassoura | sem atilhos | dois atilhos crus | separam o molho do chão e do avental |

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto, com dobras, atilhos e laço de traço mais largo. O olho é uma amêndoa igual dos dois lados; a raiz do cabelo e a beira do vime são pintadas por cima dos bicos da malha.

## Tamanhos (bytes)
| Arquivo | Antes | Agora |
|---|---:|---:|
| `elvira-moreiras.glb` | 2 343 488 | 4 400 320 |
| `elvira-moreiras.fbx` | 8 958 860 | 4 233 868 |
| `elvira-moreiras_mixamo.fbx` | 8 944 092 | 4 219 164 |
| `elvira-moreiras_leve.glb` | 454 092 | **523 032** |
| `elvira-moreiras_leve.fbx` | 866 972 | 539 708 |

Ainda sem as ações. Na Marinha (52 + ossos extra, sete ações) elas somaram ~400 KB à leve; aqui sobram ~670 KB até 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    elvira-moreiras leve    # campos por ponto e oclusão (uma vez por malha, ~7 min)
python3 personagens/elvira-moreiras/materiais.py  tampas  leve                    # uma vez, depois de `base`
python3 personagens/camponeses/comum/materiais.py pintar  elvira-moreiras leve    # com `rapido` no fim, prova sem superamostra
python3 personagens/camponeses/comum/materiais.py aplicar elvira-moreiras leve    # .glb, .fbx e, na cheia, _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/elvira-moreiras/materiais.py  mascara leve                    # depois de `pintar`, sem `rapido`
```
O mesmo com `cheia`. As cores estão em `SAIA`, `CORPO`, `LENCO`, `LINHO`, `AVENTAL`, `GIESTA`, `CABELO` e `COURO`; as variações, em `ALVOS`; a compressão da leve, em `QUALI`.
O `modelo.py` regrava os arquivos e as imagens com o atlas provisório: depois dele, rode `aplicar`.

## Limites
Da malha (não mudei):
- **Leve, olho esquerdo:** visto de cima e muito de perto, fica um triângulo preto por baixo do olho. A pálpebra abre mais do que o globo tapa. No tamanho do jogo não se vê.
- **Leve, testa:** o cabelo entra na cabeça em bicos, e uma ponta fura o lenço. A cor disfarça; muito de perto ainda se vê o recorte.
- **Leve, vime da vassoura:** restam três ou quatro dentes escuros pequenos na beira de baixo.
- **Tampas do nó do lenço e do laço da fita:** têm a UV espremida numa linha e liam a cor de enchimento do atlas. Resolvido na pintura (`tampas`), sem tocar na UV.

Da pintura:
- **Leve, boca e olhos:** poucos pontos; de perto a cara é dura.
- **Mancha da mão no avental:** só se vê de perto, e na leve quase não se vê.
- **Lenço palha, leve:** a orla da ponta puxa um nada a verde-seco com a luz fria das costas.
- **Molho, cheia:** mais escuro no mapa do que o da leve, porque as sombras entre tufos são de verdade; à distância do jogo leem-se parecidos.
- **`silhueta.png`** é a do modelo aprovado: a forma não mudou.
- Nada foi visto no Godot, com mipmaps, nem em movimento.
