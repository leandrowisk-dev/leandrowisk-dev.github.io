# Venâncio Cardo: materiais e texturas

Primeira rodada do setor Materiais, no render **#16** (`.iteracoes/016.png`, 2026-12-21).
Cada material tem agora três mapas: detalhe de cor em cinza (que multiplica a cor da
paleta), ORM (R = oclusão, G = rugosidade, B = metálico) e normal map (OpenGL, +Y).
Os mapas vêm de fotos CC0 do Poly Haven ou de geradores procedurais do estúdio. A
forma, os pesos, a pose e a cor de base não mudaram.

- Código do estúdio: `estudio/texturas.py`, com os geradores, `baixar`, `aplicar`,
  `uv_mundo`, `uv_metros` e `assar_fbx`.
- Código do personagem: `personagens/venancio-cardo/materiais.py`, chamado pelo
  `modelo.py` logo antes das saídas. No `modelo.py` só entrou essa chamada.
- Licenças: `licencas.md`, regenerado a cada build.

## Resultado

| Item | #13 (antes) | **#16 (agora)** |
|---|---|---|
| inspetor | `problemas: []` | **`problemas: []`**: as 22 cores batem com a paleta (fator × textura) |
| `.glb` | 2,63 MB | **11,32 MB** (7,73 MB de imagens, 54 JPEGs ≤ 1024 px; limite ~20 MB) |
| `.fbx` | 2,25 MB | **8,55 MB** (57 imagens embutidas: cor e rugosidade assadas, mais a normal) |
| materiais | 19 | **22** (+3 variantes de desgaste, mesma cor) |
| pares malha × material (draw calls) | 27 | **30** |
| silhueta.png | — | **idêntica** ao #13 (0 pixels diferentes) |
| preview.png | — | diferença média de 0,47 nível por pixel; a leitura de longe não mudou |

Reimportei os dois arquivos num Blender limpo:
- **`.glb`:** as 54 imagens vêm empacotadas e nenhum material texturizado fica sem
  imagem. Usa `KHR_materials_emissive_strength` e `KHR_materials_specular` (pele), e
  não usa `KHR_texture_transform`.
- **`.fbx`:** as 57 imagens vêm empacotadas. Em todo material texturizado, Base Color
  e Roughness apontam para as imagens assadas `<material>_fbx_cor.jpg` e
  `_fbx_rug.jpg`, e a normal vai pelo Normal Map. O ferro sai com metálico 0,6.

## Tabela: material → textura → fonte → escala → resolução

Ladrilho = o lado do quadrado de textura, em metros reais. A rugosidade é a média,
e o desvio no ladrilho é de pelo menos 0,035. Todos os mapas são JPEG.

| Material | Onde | Textura | Fonte | Ladrilho | Resolução | px/mm | Rug. | Normal |
|---|---|---|---|---|---|---|---|---|
| `habito` | hábito, mangas, saia, meias, capuz | lã em sarja espinha-de-peixe | Poly Haven `poly_wool_herringbone` | 27 cm | 1024 | 3,8 | 0,92 | foto |
| `habito__barra` *(nova)* | ~15 cm de baixo da saia | a mesma lã + lama seca craquelada + lã puída (`extra_lama`) | Poly Haven + estúdio | 27 cm | 1024 | 3,8 | 0,97 | foto + lama |
| `habito__gasto` *(nova)* | hábito a até 8 cm dos cotovelos | a mesma lã, lustrosa e achatada (usa a cor e a normal do `habito`) | Poly Haven | 27 cm | 1024 | 3,8 | 0,72 | foto × 0,55 |
| `tinta_preta` | forro do capuz, estola | lã batida (caban) | Poly Haven `caban` | 27 cm | 512 | 1,9 | 0,85 | foto |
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
| `ferro` | campainha, corrente, cantoneiras, ponteira, aro | riscos de polimento, marcas de martelo, ferrugem fina (metálico 0 na ferrugem) | procedural `ferro` | 8 cm | 512 | 6,4 | 0,70 | gerada |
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
- **ferro:** as fotos CC0 de ferro são chapa pintada ou ferrugem pesada. "Ferro escuro e
  fosco com ferrugem fina" e o metálico do design saíram melhor por código.
- **osso:** não há osso CC0 nas duas bibliotecas; o que aparece em "bone" são placas.
- **pele, pele morta, chifre, pergaminho, pena, corda, seda e pelo:** não há foto CC0
  adequada, e o ambientCG não baixa nesta rede (ver Dúvidas).

**Cor de detalhe.** Cada foto vira detalhe em cinza: a luminância relativa é comprimida
para média 0,9, teto 1,0 (a paleta) e piso 0,75. A rugosidade da foto é recentrada na
rugosidade do material. A paleta continua mandando.

**Variantes de desgaste.** São as três marcadas como *nova*: mesmo hex e outra
superfície, no padrão `<cor>__<superficie>` que o inspetor aceita. Faces atribuídas:
- `habito__barra`: 740 faces da saia abaixo de 15 cm do dente mais baixo, medido em 48
  setores em volta da saia para seguir os dentes;
- `habito__gasto`: 161 faces do hábito e das mangas a até 8 cm da junta do cotovelo, na
  pose de descanso;
- `osso__velho`: 650 faces, o crânio do peregrino inteiro.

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
    pessoa.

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
    os nós. O `.glb`, que o inspetor confere, continua com o Mix.
- **Godot 4:** importa direto o albedo (fator × textura), o ORM (AO pelo R, rugosidade
  G, metálico B) e a normal. Para dar profundidade à pele, ligue *Subsurface
  Scattering* no material.
- **Unity:**
  - o FBX traz a cor assada (Albedo) e a normal;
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
6. Para uma nova variante de desgaste, copie o padrão de `variantes_de_desgaste()`:
   `_variante(base, "base__superficie")` e as faces pela peça (atributo `peca`) e pela
   posição.

## Atlas: agora ou depois?
**Depois.** Hoje são 22 materiais e 30 pares malha × material. O guia recomenda no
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
  - ferrugem nas juntas e polido onde a corrente roça;
  - lábio e badalo polidos na campainha;
  - cantos do livro gastos até a madeira.

  Esses itens ficaram distribuídos pelo ladrilho (ferrugem fina, riscos, manchas,
  vincos) ou não entraram. Só a barra, os cotovelos e o crânio do peregrino viraram
  variantes.
- **Lama e desbotado não clareiam acima da paleta.** O detalhe só multiplica (≤ 1). Na
  lã quase preta, a lama aparece por ficar no teto (1,0) enquanto a lã fica em ~0,9,
  pela rugosidade (0,97) e pelo relevo craquelado. Ver Dúvidas.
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

## Closes desta rodada
Ficaram fora do repositório, no scratchpad da sessão: rosto, mão necrosada no cajado
(dois ângulos), livro, crânio do abade, crânio do peregrino, barra (geral e close) e
manga. Todos em Cycles CPU, 64 amostras, na pose de apresentação.
