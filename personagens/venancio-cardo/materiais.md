# Venâncio Cardo: materiais e texturas

Segunda rodada do setor Materiais, no render **#17** (`.iteracoes/017.png`, 2026-12-21).
A primeira rodada foi o render #16. Esta aplica as respostas do Designer (`materiais_notas`
e `superficies` no `design.json`):
- **ferro físico:** #8A8C90 com metálico 1. O escuro vem da carepa e da ferrugem, numa
  textura única que segue a peça;
- **pretos no piso:** `habito` #2A2B32 e `tinta_preta` #1F1E24;
- **barra:** a lã desce para 0,65–0,75 e a lama fica no teto.

Cada material tem três mapas: detalhe de cor em cinza (que multiplica a cor da paleta),
ORM (R = oclusão, G = rugosidade, B = metálico) e normal map (OpenGL, +Y). Os mapas vêm
de fotos CC0 do Poly Haven ou de geradores procedurais do estúdio. A forma, os pesos, a
pose e a cor de base (agora a paleta nova) não mudaram.

- Código do estúdio: `estudio/texturas.py`, com os geradores, `baixar`, `aplicar`,
  `uv_mundo`, `uv_metros` e `assar_fbx`. Nesta rodada entraram a textura única
  (`aplicar_unico`, `uv_unico`, `campos_por_texel`, `ferro_gasto`, `ruido3`, `voronoi3`)
  e as `faixas` de `da_biblioteca` (barra).
- Código do personagem: `personagens/venancio-cardo/materiais.py`, chamado pelo
  `modelo.py` logo antes das saídas. No `modelo.py` só entrou essa chamada.
- Licenças: `licencas.md`, regenerado a cada build.

## Resultado

| Item | #13 (sem textura) | #16 (rodada 1) | **#17 (agora)** |
|---|---|---|---|
| inspetor | `problemas: []` | `problemas: []` | **`problemas: []`**: as 22 cores batem com a paleta nova (fator × textura), com `habito` #2A2B32, `tinta_preta` #1F1E24 e `ferro` #8A8C90 |
| `.glb` | 2,63 MB | 11,32 MB | **12,12 MB** (8,53 MB de imagens, 54 JPEGs ≤ 1024 px; limite ~20 MB) |
| `.fbx` | 2,25 MB | 8,55 MB | **10,72 MB** (58 imagens: cor e rugosidade assadas, normal e, no ferro, o metálico assado em PNG) |
| materiais | 19 | 22 | **22** |
| pares malha × material | 27 | 30 | **30** |
| silhueta.png | — | idêntica ao #13 | **idêntica** ao #16 (0 pixels diferentes) |

Reimportei os dois arquivos num Blender limpo:
- **`.glb`:** as 54 imagens vêm empacotadas (8,53 MB) e nenhum material fica sem imagem.
  O ferro chega com Mix (detalhe × paleta) em Base Color e o ORM em Roughness e Metallic.
  No arquivo, `metallicFactor` fica no padrão 1 e o metálico vem do canal B do ORM.
- **`.fbx`:** as 58 imagens vêm empacotadas (8,09 MB). Em todo material texturizado, Base
  Color e Roughness apontam para `<material>_fbx_cor.jpg` e `_fbx_rug.jpg`, e a normal vai
  pelo Normal Map. No ferro, **Metallic aponta para `ferro_fbx_metal.png`**: o Blender lê o
  `ReflectionFactor` de volta.

### Leitura no preview (#16 → #17)
Medi a luminância (sRGB, 0–255) dos pixels de cada material no `preview.png`. A máscara
foi um render com o mesmo enquadramento e um emissivo chapado por material. O fundo fica
em ~208.

| Material (pixels) | Média #16 | **Média #17** | Mediana #16 → #17 | Linear #16 → #17 |
|---|---|---|---|---|
| `habito` (64 962 px, inclui barra e cotovelos) | 58,7 | **67,6** (+15%) | 60,2 → 70,1 | 0,047 → 0,063 (+33%) |
| `tinta_preta`, forro e estola (18 103 px) | 54,9 | **62,9** | 58,3 → 67,4 | 0,045 → 0,058 |
| `ferro` (2 756 px) | 69,1 | **90,2** | 64,8 → 84,8 | 0,065 → 0,120 |
| mozeta `cinza_mortalha__la` (9 350 px) | 88,6 | **89,1** | 97,8 → 98,1 | 0,114 → 0,115 |

- **Hábito:** clareou +33% em linear, dentro da estimativa do Designer (+20–35%). Com
  67,6 contra um fundo de ~208, continua "quase preto".
- **Ordem dos escuros:** mantida (forro 62,9 < hábito 67,6).
- **Ferro:**
  - na mediana (84,8), fica abaixo da mozeta (98,1): o corpo do sino, as cantoneiras e
    os elos leem escuros;
  - na média (90,2), empata com a mozeta (89,1), porque o lábio do sino, as arestas e os
    cravos refletem o fundo claro. Esses são os pontos de brilho que o design pede;
  - por região, a média do sino ficou em 96,9 (mediana 87,8), contra 79,0 no #16.
- **Espectral:** continua a única luz forte. Olhos, órbitas, runa e almas não mudaram
  de material.

## Tabela: material → textura → fonte → escala → resolução

Ladrilho = o lado do quadrado de textura, em metros reais. A rugosidade é a média,
e o desvio no ladrilho é de pelo menos 0,035. Todos os mapas são JPEG.

| Material | Onde | Textura | Fonte | Ladrilho | Resolução | px/mm | Rug. | Normal |
|---|---|---|---|---|---|---|---|---|
| `habito` (#2A2B32) | hábito, mangas, saia, meias, capuz | lã em sarja espinha-de-peixe | Poly Haven `poly_wool_herringbone` | 27 cm | 1024 | 3,8 | 0,92 | foto |
| `habito__barra` | ~15 cm de baixo da saia | a mesma lã, puída, no detalhe **0,65–0,75**, com lama seca craquelada no **teto** (0,90–1,0; ~28% do ladrilho) (`extra_lama` + `faixas`) | Poly Haven + estúdio | 27 cm | 1024 | 3,8 | 0,97 | foto + lama |
| `habito__gasto` | hábito a até 8 cm dos cotovelos | a mesma lã, lustrosa e achatada (usa a cor e a normal do `habito`) | Poly Haven | 27 cm | 1024 | 3,8 | 0,72 | foto × 0,55 |
| `tinta_preta` (#1F1E24) | forro do capuz, estola | lã batida (caban) | Poly Haven `caban` | 27 cm | 512 | 1,9 | 0,85 | foto |
| `cinza_mortalha__la` | mozeta | lã batida (caban), mesmas imagens de cor e normal do `tinta_preta` | Poly Haven `caban` | 27 cm | 512 | 1,9 | 0,95 | foto |
| `cinza_mortalha` | panos dos pés | trama aberta de fio grosso + manchas de terra (`extra_encardido`) | Poly Haven `hessian_230` + estúdio | 27 cm | 512 | 1,9 | 0,95 | foto |
| `cinza_mortalha__corda` | cinto, cordão do crânio | cânhamo: pernas torcidas e fibras soltas | procedural `corda` | 2,5 cm | 512 | 20 | 0,95 | gerada |
| `cinza_mortalha__pelo` | barba | tocos de pelo | procedural `pelo` | 4 cm | 512 | 13 | 0,70 | gerada |
| `tinta_preta__couro` | capa do livro, amarras, tira do tinteiro | couro gasto, vincado e riscado | Poly Haven `fabric_leather_02` | 30 cm | 512 | 1,7 | 0,55 | foto |
| `tinta_preta__madeira` | haste do cajado | madeira queimada, girada 90° (veio ao longo da haste) + rachas e craquelado de carvão (`extra_rachas`) | Poly Haven `flamed_black_veneer` + estúdio | 35 cm | 512 | 1,5 | 0,78 | foto + rachas |
| `tinta_preta__chifre` | tinteiro | estrias ao longo do chifre e faixas de crescimento | procedural `chifre` | 5 cm | 512 | 10 | 0,38 | gerada |
| `tinta_preta__pele` | pontas dos dedos | poros (usa as imagens de cor e normal da `pele`), tinta fosca | procedural `pele` | 4 cm | 512 | 13 | 0,75 | gerada |
| `osso` | crânio do abade, ossos da estola, rosário | lamelas, poros finos, rachaduras de idade (60%) | procedural `osso` | 6 cm | 512 | 8,5 | 0,55 | gerada |
| `osso__velho` *(nova)* | crânio do peregrino | osso com terra nas rachas e manchas, mais baço (média 0,85) | procedural `osso` | 6 cm | 512 | 8,5 | 0,80 | gerada |
| `osso__pergaminho` | folhas do livro | fibras, manchas de umidade com aro escuro, ondulação | procedural `pergaminho` | 15 cm | 512 | 3,4 | 0,82 | gerada |
| `osso__pena` | pena | barbas a 45°, desgrenhadas em trechos | procedural `pena` | 3 cm | 512 | 17 | 0,60 | gerada |
| `ferro` (#8A8C90, metálico 1) | campainha, corrente, cantoneiras, fecho, tiras, cravos, argolas, ponteira, arame, aro | **textura única** (atlas próprio, não repete): carepa de forja em lascas de ~3 mm, ferrugem em grão, crosta de terra (as três não metal) e metal exposto nas arestas, cravos, contato dos elos, lábio do sino, badalo e ponta da ponteira | procedural `ferro_gasto` | atlas de 45,4 cm | 1024 | 2,3 | 0,86 escuro / 0,50 metal | gerada (relevo das lascas) |
| `pele` | rosto, pescoço, mão esquerda | poros (~0,8 mm), microssulcos cruzados, manchas; specular 0,35 | procedural `pele` | 4 cm | 512 | 13 | 0,60 | gerada |
| `necrose` | mão e antebraço direitos | pele morta: sem poros, manchas largas, craquelado raro e raso; specular 0,35 | procedural `pele_morta` | 6 cm | 512 | 8,5 | 0,50 | gerada |
| `vermelho_rubrica` | fita do livro | seda: trama fina e regular | procedural `seda` | 1,2 cm | 512 | 43 | 0,50 | gerada |
| `olhos`, `espectral` | olhos, órbitas, veias, runa, folhas, tinteiro, almas | **sem textura** (emissivos limpos e acesos) | — | — | — | — | — | — |

**Biblioteca × procedural.** A foto entrou onde ganha claramente:
- lã do hábito;
- lã batida;
- trama de fio grosso;
- couro;
- madeira queimada.

O resto é procedural:
- **ferro:** as fotos CC0 de ferro são chapa pintada ou ferrugem pesada. Além disso, o
  design pede o metal exposto em lugares certos (arestas, lábio, badalo), o que uma foto
  repetida não dá. Ver "Ferro: textura única".
- **osso:** não há osso CC0 nas duas bibliotecas; o que aparece em "bone" são placas.
- **pele, pele morta, chifre, pergaminho, pena, corda, seda e pelo:** não há foto CC0
  adequada, e o ambientCG não baixa nesta rede (ver Dúvidas).

**Cor de detalhe.** Cada foto vira detalhe em cinza: a luminância relativa é comprimida
para média 0,9, teto 1,0 (a paleta) e piso 0,75. A rugosidade da foto é recentrada na
rugosidade do material. A paleta continua mandando.

**Barra (rodada 2).** Com `faixas={"base": (0,65, 0,75), "extra": (0,90, 1,0)}`, a lã da
foto vai para 0,65–0,75 (p1–p75 medidos: 0,66–0,72) e a lama para 0,90–1,0: as placas
ficam no teto e as fendas descem até 0,90. A lama lê clara sem cor nova. Os valores
são multiplicadores lineares, a mesma leitura do piso 0,75 dos tecidos (ver Dúvidas).

**Variantes de desgaste.** São três, agora registradas pelo Designer em `superficies`:
mesmo hex e outra superfície, no padrão `<cor>__<superficie>` que o inspetor aceita.
Conferi com o design: `habito__gasto` tem rugosidade 0,72 e normal × 0,55; `osso__velho`
tem detalhe médio 0,85 e rugosidade 0,80. Faces atribuídas:
- `habito__barra`: 740 faces da saia abaixo de 15 cm do dente mais baixo, medido em 48
  setores em volta da saia para seguir os dentes;
- `habito__gasto`: 161 faces do hábito e das mangas a até 8 cm da junta do cotovelo, na
  pose de descanso;
- `osso__velho`: 650 faces, o crânio do peregrino inteiro.

## Ferro: textura única (rodada 2)
O design pede o metal só nas arestas, nos cravos, no lábio do sino e no badalo, com
~50% de carepa na corrente e nas ferragens e ~65% na campainha. Um ladrilho repetido
espalharia o metal ao acaso. Por isso o ferro ganhou um **atlas só dele**:
- `uv_unico` empacota as ilhas das faces de ferro do `cajado` e dos `acessorios` (já em
  metros) num quadrado 0–1, girando quando ajuda e com 4 px de margem. O atlas cobre
  45,4 cm de lado, com 0,44 mm por texel (2,3 px/mm) e 60% de ocupação;
- `campos_por_texel` rasteriza cada triângulo e dá a cada texel a posição no mundo (pose
  de descanso), a normal, a face e a peça;
- o padding de 8 px (`dilatar`) evita que o mipmap puxe o fundo.

**Onde o metal aparece** (`materiais.ferro_por_texel`). Cada peça solta recebe um papel
pela forma, e cada papel define a exposição:

| Papel | Exposição |
|---|---|
| placas (cantoneiras, tiras, fecho, trinco, grampo, aro do tinteiro) | 0,15 + 0,85·e^(−d/4 mm), com d = distância à aresta viva mais perto (> 35°) |
| elos, argolas, asa | onde roçam em outra peça (distância < ~3 mm, `BVHTree.find_nearest_range`) |
| cravos e badalo | quase todo exposto |
| sino | lábio: ~1,5 cm por fora e ~3,5 cm por dentro (onde o badalo bate). O resto leva crosta de terra das covas |
| ponteira | arestas, mais ~1 cm raspado no chão na ponta; terra subindo ~3 cm |
| arame | sob as amarras: fica em grupo próprio, 85% coberto |

Um ruído 3D de 1–2 cm (`ruido3`) quebra a borda. A fração escura é calibrada por quantil
em cada peça do design.

**Cobertura escura medida:**

| Peça | Escuro |
|---|---|
| campainha | **65,0%** (sino 70,7%; badalo e haste 0%) |
| corrente | **50,0%** |
| livro | **50,0%** |
| ferragens do cajado (ponteira e cravos) | **49,8%** |
| tinteiro | **50,0%** |
| arame | 84,4% |

**Valores** (p1, mediana e p99 fora da transição; a borda de 1–2 texels, 6% do atlas,
mistura as duas camadas):

| Camada | Detalhe (valor na imagem) | Efetivo sobre #8A8C90 | Rugosidade | Metálico (ORM B) |
|---|---|---|---|---|
| carepa, ferrugem e terra | 0,30 / 0,36 / 0,39 | 38 / 46 / 51 sRGB | 0,81 / 0,86 / 0,90 | 0 |
| metal exposto | 0,91 / 0,93 / 0,96 | 126 / 130 / 134 sRGB | 0,48 / 0,50 / 0,52 | 1 |

- **Carepa:** cada lasca de ~3 mm (`voronoi3`) tem um tom, entre 0,345 e 0,395 na imagem,
  com fendas mais escuras e ásperas.
- **Ferrugem fina:** grão escuro (~0,30) e mais áspero (0,88–0,90). Nada de laranja, porque
  o detalhe é cinza.
- **Terra:** torrões de ~6 mm no sino e na ponteira.
- **Metal exposto:** manchas leves, marcas de martelo de ~8 mm e um risco anisotrópico
  na rugosidade.
- **Relevo:** a carepa fica ~0,1 mm acima do metal e a crosta ~0,25 mm, e a borda das
  lascas dá o degrau na normal.

**Como li "detalhe 0,30–0,40".** O design pede um efetivo de ~45–55 sRGB, e #8A8C90 ×
0,35 ≈ 49 só fecha se o detalhe for o **valor na imagem** (sRGB). Como multiplicador
linear, os mesmos 0,30–0,40 dariam ~76–88 sRGB, quase a mozeta. No primeiro teste foi o
que aconteceu: o sino leu cinza médio. Por isso o ferro usa o valor na imagem (0,074–0,133
em linear).

## Como o UV ficou
- **Tudo em metros** antes da textura (1 unidade de UV = 1 m):
  - corpo e props: `uv_metros` reescala cada ilha do UV existente (MakeHuman e
    `props.py`) em volta do próprio centro. A forma e as costuras não mudam. Antes, o
    rosto tinha 1,09 un/m e a mão 0,60 un/m, e os poros sairiam 1,8× maiores na mão;
  - roupa: `uv_mundo` faz uma projeção de caixa num prisma de 8 lados com três faixas
    de inclinação (0°, ±45° e tampas). Nas paredes, V = altura, e nas mangas o prisma
    gira em volta do eixo do braço (T-pose).
- **Escala por material no próprio UV.** `aplicar` multiplica o UV das faces do
  material por 1/ladrilho e traz cada ilha para perto de 0–1. Não há nó Mapping nem
  `KHR_texture_transform`. Isso resolve de uma vez:
  - o problema do Godot (uma escala de UV por material);
  - o Unity, que não lê tiling no FBX;
  - o three.js sem a extensão.
- **Estiramento medido** (valor singular maior ÷ menor, por face):

  | Peça | Mediana | p90 | Área acima de 1,3× |
  |---|---|---|---|
  | saia | 1,04 | 1,09 | 2,6% |
  | mangas | 1,05–1,06 | 1,10–1,12 | 0% |
  | tronco | 1,04 | 1,09 | 0,1% |
  | capuz | 1,04 | 1,10 | 1,0% |
  | mozeta | 1,04 | 1,10 | 1,0% |
  | meias | 1,03 | 1,08 | 0% |

  Antes da faixa de ±45° e do eixo do braço, as mangas tinham 12–15% da área acima
  de 1,3×.
- **Densidade entre vizinhas:**
  - hábito: 3,8 px/mm; forro, estola e mozeta: 1,9 px/mm. A razão entre vizinhas
    fica em no máximo 2×;
  - todos acima de 1,4 px/mm, ou seja, 3× ou mais os 5 px/cm de referência de 3ª
    pessoa;
  - o ferro tem atlas único de 2,3 px/mm. Não repete, então não tem emenda de ladrilho, e
    o ruído 3D é contínuo entre ilhas.

## Exportação
- **`.glb`:**
  - nós do guia, seção 4: Image (cinza, sRGB) → Mix MULTIPLY com a paleta no B → Base
    Color; ORM (Non-Color) → Separate Color → Roughness (G) e Metallic (B), e R →
    grupo "glTF Material Output" › Occlusion; normal → Normal Map;
  - o exportador guarda os JPEGs originais sem recodificar;
  - o mesmo ORM serve para `metallicRoughnessTexture` e `occlusionTexture`;
  - as imagens compartilhadas entram uma vez só: cor e normal do `habito` com o
    `habito__gasto`, `caban` com mozeta e forro, `pele` com `tinta_preta__pele`.
- **`.fbx`:**
  - `humano.exportar_fbx` agora tem `path_mode="COPY"`, `embed_textures=True` e a
    lista `GANCHOS_FBX`;
  - `texturas.assar_fbx` grava `srgb(paleta × detalhe)` e a rugosidade em cinza, liga as
    duas direto no Principled, põe o metálico constante do design, exporta e restaura
    os nós. O `.glb`, que o inspetor confere, continua com o Mix;
  - **metálico do ferro: assado.** `ferro_fbx_metal.png` vai direto em Metallic. É um
    RGBA com RGB = metálico e A = suavidade (1 − rugosidade), o formato *Metallic +
    Smoothness* do Unity. Os outros materiais seguem com o metálico constante (0).
- **Godot 4:** importa direto o albedo (fator × textura), o ORM (AO pelo R, rugosidade
  G, metálico B) e a normal. Para dar profundidade à pele, ligue *Subsurface
  Scattering* no material.
- **Unity:**
  - o FBX traz a cor assada (Albedo) e a normal;
  - **o importador de FBX do Unity não lê metálico.** No `FBXMaterialDescriptionPreprocessor`
    (UnityCsReference), o caminho Phong/Lambert lê só cor, opacidade, normal, emissão e
    `Shininess`, e nunca define `_Metallic`. Logo, "constante 1" também não chegaria, e
    o ferro abre com metálico 0: carepa escura com arestas cinza-claras foscas, uma
    leitura que segura "ferro escuro";
  - por isso escolhi **assar**. Para o brilho metálico nas arestas, use *Extract Textures*
    e ligue `ferro_fbx_metal.png` em *Metallic*, com *Smoothness Source* = *Metallic
    Alpha*. O Blender (testado) e importadores que leem `ReflectionFactor` ligam o mapa
    sozinhos;
  - se aparecer o aviso "not marked as normal map", clique em *Fix Now*;
  - o shader Standard não usa mapa de rugosidade (usa *Smoothness* no alfa); o
    `<material>_fbx_rug.jpg` vai embutido para um conversor de URP/HDRP;
  - use *Extract Textures* se quiser editar as imagens.
- **three.js:** o `GLTFLoader` lê tudo, inclusive `KHR_materials_specular` na pele.

## Como reaplicar ou trocar uma textura
1. Edite a linha do material em `TEXTURAS` (`materiais.py`):
   `"material": ("gerador", ladrilho_m, dict(n=…, rug=…, forca=…, biblioteca=(fonte, asset, {opções}), uso="…"))`.
   - **Trocar a foto:** mude o `asset` (id do Poly Haven ou do ambientCG). Use
     `escala_m` = o tamanho real da foto (`dimensions` da API, em mm ÷ 1000), ou
     menos se quiser o detalhe mais fino.
   - **Opções da foto** (`da_biblioteca`):
     - `contraste` (1,0 = ±4% de desvio na cor);
     - `girar` (90°, para o veio correr em V);
     - `extra` (`"lama"`, `"encardido"` ou `"rachas"`, somados por cima);
     - `forca` (multiplica a normal da foto).
   - **Trocar para procedural:** tire o `biblioteca=` e escolha um gerador de
     `texturas.GERADORES`:
     - `la_grossa`, `tecido`, `linho`, `seda`, `la_feltrada`;
     - `couro`, `madeira`, `metal`, `ferro`;
     - `osso`, `chifre`, `pergaminho`/`papel`, `pena`, `corda`;
     - `pele`, `pele_morta`, `pelo`, `la_com_lama`.

     Os parâmetros do gerador vão no mesmo `dict` (por exemplo, `rachas=1.0`,
     `sujeira=1.0`, `media=0.85`).
   - **Escala:** `ladrilho_m` é o lado do quadrado em metros. Para o gerador, use
     fios/células por ladrilho ÷ tamanho real (a `la_grossa` tem 24 fios por ladrilho:
     3 cm dá 8 fios/cm).
2. Rode `python3 personagens/venancio-cardo/modelo.py`. Os mapas ficam em cache em
   `estudio/vendor/texturas/gerado/`, e a chave muda com os parâmetros. O
   `licencas.md` se reescreve sozinho.
3. Para forçar a regeneração de tudo, aumente `VERSAO_GERADORES` em
   `estudio/texturas.py` ou apague `estudio/vendor/texturas/gerado/`.
4. **Numa sessão nova** (sem `estudio/vendor/`):
   - `baixar` busca de novo pelas URLs da API, e as fotos ficam em
     `estudio/vendor/texturas/<fonte>/<asset>/` com um `info.json` (data e URLs);
   - se a rede falhar, `aplicar` usa o gerador da mesma linha, com o ladrilho
     procedural, e o build não quebra. Testado com um asset inexistente;
   - o `licencas.md` marca esse caso como "plano B".
5. Não chame `aplicar` duas vezes no mesmo material na mesma sessão: o UV já foi
   escalado (o código recusa). Mude a tabela e regenere.
6. **Ferro (textura única):**
   - a fração escura por peça fica em `FERRO["alvo"]` (`materiais.py`);
   - a exposição por papel (largura da aresta, do lábio e do contato) fica em
     `ferro_por_texel`;
   - as faixas de cor e de rugosidade e o tamanho das lascas ficam em
     `texturas.ferro_gasto`.

   Os mapas são refeitos a cada build, em `estudio/vendor/texturas/gerado/unico/`, porque
   dependem da geometria. Para usar o mesmo esquema noutro material, chame
   `T.aplicar_unico(mat, gerador, n=1024, por_campos=f)`, onde `f(campos)` devolve os
   parâmetros por texel e `gerador(campos, **p)` devolve (cor linear, rugosidade, altura
   em mm, metálico). Serve para peças pequenas, que cabem em 1024 px.
7. Para uma nova variante de desgaste, copie o padrão de `variantes_de_desgaste()`:
   `_variante(base, "base__superficie")` e as faces pela peça (atributo `peca`) e pela
   posição.

## Atlas: agora ou depois?
**Depois.** O ferro já é um atlas único próprio (rodada 2). Hoje são 22 materiais e 30
pares malha × material. O guia recomenda no
máximo 8. Não fiz o atlas nesta rodada, por três motivos:
1. **O detalhe é repetível.** O hábito repete ~6× na altura da saia e a pele ~10× no
   rosto. Um atlas de ladrilhos não repete pelo *wrap* da GPU: cada pedaço do atlas
   precisaria de UV único. No 1024 px que o `.glb` comporta, o corpo inteiro daria
   ~0,5 px/mm, e a trama, os poros e o veio sumiriam.
2. **O atlas certo é um "bake único" por malha** (corpo, roupa, props), de 2048–4096
   px, com o detalhe repetível assado dentro e as máscaras de desgaste por posição.
   Isso pede:
   - um UV sem sobreposição na roupa (hoje é projeção de caixa sobreposta);
   - uma decisão de orçamento: 3 mapas de 4K passam dos 20 MB em JPEG.
3. **O desgaste localizado que ficou de fora pede esse mesmo bake** (ver
   Simplificações). Fazer o atlas e o desgaste juntos é uma rodada só; fazer o atlas
   agora e o desgaste depois seria assar duas vezes.

**Quando fazer:** quando o personagem for para um alvo com orçamento de draw calls
(mobile, multidão) ou quando o Diretor quiser o desgaste localizado. Para um herói
único em PC ou web, 30 pares é aceitável. Os candidatos a juntar primeiro são as
variantes de mesma cor numa mesma malha: `tinta_preta`, `__couro`, `__madeira` e
`__chifre` nos props, e `habito`, `__barra` e `__gasto` na roupa.

## O que ficou simplificado
- **Desgaste por posição que não coube sem bake único:**
  - pega polida e mais clara da haste (fica quase toda sob a mão);
  - olheiras e rugas da testa;
  - lustro no peito;
  - desbotado nos ombros e na ponta do capuz;
  - terra na sola e na ponta dos panos;
  - lama nos tornozelos das meias (escondidos pela bota de pano);
  - pingos de cera na mozeta;
  - escorrido de tinta na boca do chifre;
  - ~~lábio e badalo polidos na campainha~~ e ~~polido onde a corrente roça~~: feitos na
    rodada 2 (ferro com textura única), junto com a crosta de terra no sino, a ponta
    raspada da ponteira e as arestas gastas das cantoneiras;
  - cantos do livro gastos até a madeira.

  Esses itens ficaram distribuídos pelo ladrilho (ferrugem fina, riscos, manchas,
  vincos) ou não entraram. Só a barra, os cotovelos e o crânio do peregrino viraram
  variantes.
- **Lama e desbotado não clareiam acima da paleta.** O detalhe só multiplica (≤ 1). Na
  barra, a lama aparece porque fica no teto (0,90–1,0) e a lã desce para 0,65–0,75 (rodada
  2), com a rugosidade 0,97 e o relevo craquelado.
- **A barra agora tem um degrau de tom na borda:** a lã vai de 0,9 no `habito` para ~0,70
  na `habito__barra`. A linha segue as faces, em zigue-zague acima dos dentes, e lê como
  barra suja e úmida. Esfumar pediria o bake único ou a cor de vértice.
- **Bordas das variantes são duras**, seguindo as faces: a linha da lama na barra e a
  mancha lustrosa no cotovelo. Lê como mancha real, mas não esfuma.
- **A barba continua uma casca cinza sólida.** O `pelo` dá relevo e variação, mas sem
  alfa (cutout) a pele não aparece entre os pelos.
- **A transição necrose → pele** segue as arestas do MakeHuman (zona de material). A
  textura não esfuma essa borda.
- **A AO do ORM é só micro-oclusão** do ladrilho (procedural) ou da foto. Não há bake
  de AO da geometria, como a terra nas órbitas e suturas do crânio do peregrino, que
  ficou só no ladrilho.
- **A rugosidade não vai para o Unity Standard** (ver Exportação).

## Dúvidas para o Diretor e o Designer
### Rodada 2 (render #17)
1. **Unidade do "detalhe".** Para o ferro, li 0,30–0,40 como valor na imagem, porque só
   assim dá o efetivo de ~45–55 sRGB do design (medido: 38–51). Na barra, mantive
   0,65–0,75 como multiplicador linear, a mesma leitura do piso 0,75 dos tecidos que o
   design cita. Como valor na imagem, a barra ficaria com ~0,38–0,52 em linear, quase
   metade do hábito, e viraria uma faixa preta. O Designer confirma as duas leituras?
2. **Ferro no preview.** A mediana do ferro (84,8) fica abaixo da mozeta (98,1), mas a
   média (90,2) empata com a dela (89,1), por causa do lábio do sino e das arestas claras.
   Se o Designer quiser o ferro mais escuro também na média, há dois caminhos (não
   apliquei nenhum):
   - baixar a carepa para 0,30–0,35;
   - estreitar o lábio.
3. **Props avulsos (`props/*.glb`)** saem do `props.py` sem textura, só com o fator. Com o
   ferro físico, a campainha, a corrente, o livro, o cajado e o tinteiro avulsos ficam
   **aço claro e liso** (#8A8C90, metálico 1), sem a carepa. Deixei os arquivos
   regenerados com a paleta nova. O `cranio_cinto.glb`, que mudou só em bytes, voltou
   do HEAD. O setor Props decide se exporta os avulsos depois do `materiais.py`, para
   levarem as texturas.
4. **Unity e metálico:** ver Exportação. O FBX leva o mapa, mas o Unity não o liga sozinho.

### Rodada 1 (render #16), respondidas pelo Designer
Os itens 1 (pretos no piso), 2 (ferro físico) e 3 (variantes registradas) foram aplicados
nesta rodada. Os itens 4–6 continuam valendo.

1. **Paleta abaixo do piso do guia.** `tinta_preta` #0D0C10 (13 sRGB) e `habito`
   #1C1D22 (28) ficam abaixo de 30–50 sRGB. Como a textura só multiplica, a lama da
   barra e o desbotado do capuz não podem clarear além do hex. Se o Designer quiser a
   lama mais visível, as opções são:
   - aceitar uma variante com hex próprio (cor nova: decisão dele);
   - subir um pouco o `habito`.
2. **Ferro com metálico 0,6 e albedo 58 sRGB** (design) contra o guia, que pede
   metálico 0 ou 1 e albedo de metal ≥ 140. Mantive 0,6 no metal limpo e 0 na
   ferrugem, para não mudar a leitura "ferro escuro e fosco". Opções para o Designer:
   - metálico 1 com um hex mais claro;
   - 0 (dielétrico escuro).
3. **Três variantes novas fora do `design.json`:** `habito__barra`, `habito__gasto` e
   `osso__velho` (mesmo hex, padrão aceito pelo inspetor). Peço ao Designer que as
   registre em `superficies`.
4. **ambientCG não baixa nesta rede.** A API responde, mas o download redireciona para
   `acg-download.struffelproductions.com`, que o proxy bloqueia. O código está pronto
   (zip 1K-JPG, mapas Color/NormalGL/Roughness/AO/Metalness) e cai no gerador. Se
   quiserem as fotos do ambientCG (há corda, papel e mais couros), é preciso liberar
   esse host.
5. **Licença conferida pela política das bibliotecas.** As APIs do Poly Haven e do
   ambientCG não trazem campo de licença por asset. `texturas._licenca` recusa o asset
   se o campo aparecer e não for CC0. As páginas de licença (`polyhaven.com/license`,
   `docs.ambientcg.com/license`) não abrem nesta rede, então não as reli aqui; o
   registro se apoia na política CC0 1.0 dos dois sites. Todas as texturas usadas são
   CC0 (Poly Haven) ou geradas pelo estúdio, sem marca, e liberadas para uso comercial
   sem crédito obrigatório (os autores estão listados no `licencas.md` por cortesia).
6. **Atlas e bake único:** ver "Atlas: agora ou depois?". Quando o Diretor quiser, o
   próximo passo é o UV único da roupa (Modelador ou Materiais) e o bake 2K–4K por
   malha, com o desgaste localizado.

## Closes
Ficaram fora do repositório, no scratchpad da sessão, em Cycles CPU na pose de
apresentação:
- **rodada 1:** rosto, mão necrosada no cajado (dois ângulos), livro, crânio do abade,
  crânio do peregrino, barra (geral e close) e manga, com 64 amostras;
- **rodada 2:** campainha (3/4 e de baixo), livro (dois ângulos), corrente, barra (geral e
  close) e ponteira, com 48 amostras.
