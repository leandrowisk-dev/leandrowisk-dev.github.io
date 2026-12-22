# Venâncio Cardo: props

Setor **Props**, rodada do design v2 e cinto v3 (22/12/2026). Cada prop é uma função de
`props.py` modelada no referencial dele. `props.montar()` acha o lugar de cada um por
raio/BVH no pano **que recebe**: não há número de vértice nem posição fixa de roupa. Vale
para a roupa de feffb85 (saia pregueada, painel das costas de 225 mm, cintura justa).

- Regerar: `python3 personagens/venancio-cardo/modelo.py` (também regrava `props/*.glb`).
- Conferir: `python3 estudio/inspecionar_glb.py personagens/venancio-cardo`.
- Posições, folgas e triângulos saem no log, em `[venancio] props: ...`.

## Ganchos no modelo.py (3)
Sem eles o modelo ainda sai inteiro, com um aviso no log: a coluna e a franja viajam na
malha do tinteiro e abaixo de 0,80 m não seguem os `sec_barra`; o livro usa as âncoras velhas.

1. No dicionário passado a `PR.montar`, acrescente `"ossos_escapulario": True` e, quando o
   cinto existir, `"ancoras_cinto": ANCORAS_CINTO`.
2. Na lista de `montar_malha("acessorios", [...])`, depois do rosário:
   ```python
   (PROPS_OBJ["escapulario_coluna"], "escapulario_coluna"),
   (PROPS_OBJ["escapulario_franja"], "escapulario_franja"),
   ```
3. Em volta da linha `POSE_SEC, TESTE_SEC, _ = ANIM.aplicar(...)`:
   ```python
   vars(ANIM).update(PR.SEC)      # antes: CORRENTE, LIVRO_CENTRO, FITA, CRANIO e ROSARIO medidos
   POSE_SEC, TESTE_SEC, _ = ANIM.aplicar(...)
   PR.pesos_finais(roupa, corpo, acessorios, ANIM)      # depois: pesos do pano, já com os sec_, e a alma
   ```

**`ANCORAS_CINTO`** = `{nome: {"pos": (x, y, z), "normal": (x, y, z)}}`, em T-pose:
- `pos` é o **fundo da argola, por dentro do arame** (onde a tira apoia), em z ≈ 0,912. Se vier
  acima de 0,922, o código entende que é o centro ou a presilha e desce para 0,912;
- os nomes são achados por trecho: um com `tinteiro`, um com `cranio` e dois com `livro` ou
  `corrente` (a ordem frente/trás sai do ângulo);
- o que faltar é calculado pela regra do arco (−160, −265, +160 e +250 mm) sobre a saia, e o
  Props põe uma **argola provisória** numa presilha que abraça a corda. Ela some sozinha
  quando a âncora chega. As quatro somam 384 triângulos.

## Pega do cajado (render #13)

| Item | Valor |
|---|---|
| Ancoragem | `PEGA_NO_OSSO = (-0,0339, 0,0890, 0,0116)` m no espaço do pose bone `RightHand` (−X = normal da palma, Y = ao longo da mão, Z = eixo da haste). É fixa: os dedos não movem o cajado. |
| Como foi achada | Pega real do #12 (círculo pelas juntas do médio, dedos do #12) em (-0,4483, -0,2355, 1,1558), levada ao osso e recuada **5,7 mm** em −X até a palma dar +0,5 mm |
| Pega na pose | **(-0,4444, -0,2397, 1,1558)**, eixo (-0,0145, -0,0177, 0,9997): 1,3° da vertical |
| Haste | Ø 37 mm na pega (`R_PEGA = 0.0185`) e 41 mm no topo. A ponteira fica em z = 0 e o trecho visível vai até 1,82 m. |
| Dedos finais (Z, falanges 1/2/3) | indicador 32/35/25, médio 37/46/29, anelar 31/43/25, mínimo 17/23/29. Os ajustes sobre o design são +2/−5/−5, +5/+1/−3, −3/−1/0 e −3/−2/−1. |
| Polegar final (XYZ) | Thumb1 [-30,0,-10], Thumb2 [0,0,-10], Thumb3 [0,0,-10]. Os ajustes sobre o design são (−10,0,−10), (0,0,−10) e (0,0,−10). |

**Folgas mão × haste** (mm; negativo = dentro). Medidas na pose, vértice a vértice:
pele + cascas da mão, ±7 cm do punho, contra a malha real da haste. O log
`props: pega` imprime `folgas_mm` e `folgas_pele_mm` a cada regeneração.

| Região | Antes (#12, mesmo método) | **Depois (#13)** | #13 só pele |
|---|---|---|---|
| palma | −5,2 | **+0,5** | +1,5 |
| indicador 1/2/3 | +0,4 / +0,2 / +0,3 | **+5,0 / +2,1 / −0,2** | +5,9 / +3,0 / +0,9 |
| médio 1/2/3 | −1,3 / +6,1 / +9,3 | **+3,8 / +1,8 / −0,4** | +4,7 / +2,7 / +0,8 |
| anelar 1/2/3 | −0,8 / −0,8 / +0,1 | **+4,7 / +1,9 / −0,2** | +5,7 / +2,8 / +1,0 |
| mínimo 1/2/3 | −5,8 / −13,2 / −15,7 | **+2,2 / +1,9 / −0,4** | +3,2 / +2,9 / +0,8 |
| polegar 1/2/3 | +15,3 / −11,5 / −17,6 | **+23,3 / +2,1 / +0,7** | +23,5 / +2,9 / +1,7 |

A tolerância é nenhum vértice mais de 1 mm dentro e vão ≤ 3 mm nas polpas das
falanges 2–3, na falange 3 do polegar e na palma. Ela **fecha**: o pior caso dentro é
−0,4 mm (nas cascas; a pele fica toda de fora) e o maior vão é 2,1 mm. A base do
polegar fica isenta. Ordem seguida e exceções (indicador e médio) no `modelo.md`,
"Pega do cajado".

## Props → malhas → pesos → triângulos

| Prop | Malha | O que tem | Pesos | Triângulos |
|---|---|---|---|---|
| Cajado | `cajado_haste` | haste, ponteira, amarras, arame, crânio do abade com mandíbula e órbitas acesas | RightHand | 4 166 |
| Campainha | `campainha` | argola, 2 elos, asa, sino e badalo | RightHand (`sec_campainha_1`) | 864 |
| Livro | `livro_capa` | capa, miolo, ferragens, runa, luz das folhas, fita | 70% a saia no ponto de apoio, 30% `sec_livro` (na fita, `sec_fita_1`) | 2 334 |
| Corrente | `corrente` | V raso entre 2 argolas + toco de 2 elos, o último partido | elo da argola: metade Hips, metade `sec_corrente_1`; elo do livro: a mesma mistura do livro, com `sec_corrente_2`; toco: Hips | 776 (+152 provisórios) |
| Tinteiro | `tinteiro_chifre` | chifre, aro, tira, luz, pena | saia no ponto em que encosta; a tira passa da argola (Hips) para ele | 792 (+116) |
| Crânio do peregrino | `cranio_cinto` | crânio sem mandíbula, arreio, cordão | saia no ponto em que encosta; o cordão faz a passagem | 1 004 (+116) |
| Rosário | `rosario` | 3 voltas de 16 contas, fio com 16 e falange final | cada conta: a pele embaixo dela; fio: `sec_rosario_1` | 2 140 |
| **Coluna das costas** | `escapulario_coluna` | 14 vértebras (4 cervicais, 6 torácicas, 4 lombares), sacro, 30 pontos de costura, cordão da medula | cada vértice: o ponto do painel embaixo dele | 2 098 |
| **Franja** | `escapulario_franja` | 5 falanges, cada uma no seu cordão | o ponto da barra onde o cordão nasce | 430 |
| Almas (3) | `alma_chamada`, `alma_ombro`, `alma_chao` | chamas | `sec_rosario_1` / Spine2 / Hips | 894 |
| **Total** | | | | **15 498** (15 882 com as provisórias) |

Antes desta rodada eram 13 172, sem contar as 2 almas que saíram. O saldo novo é de
**+2 326** com o cinto de verdade e +2 710 com as argolas provisórias.

## O que mudou nesta rodada
- **Coluna:** a base de cada osso é moldada na dobra do pano, por raio, vértice a vértice. A
  medida do design (22, 30 e 40 mm) virou a largura do **corpo** da vértebra. Com os
  transversos ela vai a 47–56, 57–68 e 75–84 mm: com 40 mm no total, a lombar sumia ao lado do
  sacro de 90 mm e lia como bolinha. São no máximo 37% da largura do painel de 225 mm.
- **Franja:** falanges de 46 a 53 mm, a prumo, em cordões de ~15 e ~19 mm alternados.
- **Livro:** pende do **meio do topo da tábua de trás** (antes, da tábua da frente junto à
  lombada). Assim o peso fica debaixo da argola e o livro encosta na saia. Ele tomba até 5°
  para acompanhar a abertura da saia.
- **Corrente:** sem voltas na corda. O toco pende da argola da frente.
- **Rosário:** três voltas assentadas por raio na pele e na manga justa, contas de Ø 13 mm.
- **Crânios:** órbitas de borda viva, nariz em pera, arco zigomático solto da têmpora, fossa
  temporal, dentes separados (um falta, um quebrou). O do abade ganhou mandíbula com queixo e
  ramo em placa. O fundo dos furos usa `tinta_preta`, que já está na paleta.
- **Almas:** saíram `alma_cranio` e `alma_baixa`.
- **Alma do chamado:** flutua à frente e acima da mão esquerda (`ALMA_CHAMADA`: 17 cm à frente e
  19 cm acima do alto do fio; o meio da chama fica a ~26 cm do punho). Ela anda no osso
  `sec_rosario_1`, que pende a prumo da mão: assim fica em pé e fora do corpo com o punho em
  qualquer giro. Presa à mão, ela girava com o punho e entrava na barriga no `idle-loop`. O
  gancho 3 faz essa troca. No Mixamo ela volta para LeftHand.

## Folgas medidas
Em mm (negativo = dentro), com a roupa do commit feffb85 e os 3 ganchos aplicados numa cópia de teste.

| Medida | Parado (T-pose) | `idle-loop` | `walk-loop` |
|---|---|---|---|
| Base das vértebras × painel | 0,3 a 1,1 | 0,1 a 3,5 | 0,1 a 3,5 |
| Crânio × saia | +0,7 | +0,7 | +0,5 |
| Tinteiro × saia (o pior é a tira, atrás da argola) | −1,7 | −1,7 | −4,0 |
| Livro × saia, na tábua inteira | +4,0 | — | — |
| Livro × saia, só nos vértices | +11,4 | +28,8 | −2,8 |
| Falanges × saia | 6,5 a 14,5 | +7,0 | +2,9 |
| Alma do chamado × roupa | 155 | 119 | 96 |
| Alma do chamado × corpo | 106 | 157 | 151 |
| Tinteiro × crânio | 70 | — | — |
| Tinteiro × ponta da corda | 0,1 | — | — |

Parado, a base das vértebras é a faixa dos vértices mais baixos de cada osso. Nas animações
entram os que nascem a até 1,6 mm do pano, por isso o máximo sobe: a pose acrescenta ~2 mm.
No `idle-loop` o livro fica ~17 mm mais longe da saia do que parado. No `run-loop` o tinteiro
entra até 24 mm na saia, o livro até 48 mm e a alma encosta na roupa.

## Referencial de cada prop e `.glb` avulsos (`props/`)
Sem esqueleto, com os mesmos materiais e a origem no ponto abaixo (Z para cima no Blender).

| Arquivo | Origem |
|---|---|
| `cajado.glb` (com a campainha) | centro do punho fechado; +Z = haste para cima, -Y = para onde o crânio olha |
| `campainha.glb` | argola de suspensão; pende em -Z |
| `livro.glb` | argola da corrente, no meio do topo da tábua de trás; -Y = capa da frente |
| `corrente.glb` | argola do livro (o fundo do V) |
| `tinteiro.glb` | fundo da argola do cinto; -Y = para fora do corpo |
| `cranio_cinto.glb` | fundo da argola do cinto |
| `rosario.glb` | centro do punho esquerdo |
| `ossos_escapulario.glb` | coluna e franja no lugar do personagem (origem no chão) |
| `almas.glb` | base de cada chama, lado a lado a cada 15 cm |

### Como trocar ou reusar na engine
- **Soltar o cajado (cai no chão, vai para um suporte):**
  1. Esconda as malhas `cajado_haste` e `campainha` do personagem.
  2. Instancie `props/cajado.glb` na transformação global que a mão tem naquele
     quadro. A pega fica na origem, então o objeto cai ou encaixa pelo centro do
     punho.
  3. Para guardar num suporte, ponha a ponteira (z = -1,156 no referencial) no chão
     do suporte.
- **Prender um prop avulso a outro personagem:**
  - Godot 4: crie um `BoneAttachment3D` no osso (`mixamorig:RightHand` para o
    cajado) e ponha o `.glb` como filho. Ajuste o offset uma vez, para a pega cair
    no centro da mão fechada daquele personagem.
  - Unity: faça do prefab um filho do Transform do osso.
  - three.js: `bone.add(gltf.scene)`.
- **Trocar a forma mantendo o encaixe:** escreva outra função em `props.py` com o
  mesmo referencial (origem na pega, +Z = comprimento, -Y = frente) e chame-a em
  `montar()` no lugar da atual. A posição no corpo continua certa.
- **Livro, tinteiro e crânio** são reaproveitáveis como objetos de cenário: a origem
  fica no ponto de pendurar.

## UV e densidade de texel
- Toda peça nasce com UV em metros:
  - nos tubos e tornos (haste, amarras, chifre, sino, elos, cordões) a UV é
    analítica: **U** dá a volta na peça e **V** segue o comprimento, que é a
    direção do veio da haste e das estrias do chifre;
  - nas outras peças (crânios, tábuas, cantoneiras, almas) é Smart UV Project
    escalado para metros.
- A haste tem 3 ilhas ao longo do comprimento, para caber inteira sem baixar a
  densidade.
- Cada prop é empacotado na própria área 0–1, sem rotação (o veio continua em V),
  sem ilhas sobrepostas (conferido com `uv.select_overlap` nos 8 `.glb` da rodada #11: 0 faces) e
  com margem de 0,8–1 %.
- **Densidade igual em todos os props: 1 058 px/m numa textura de 1024 px**
  (≈ 10 px/cm, nível close-up do guia), ou seja, **1,033 unidades de UV por
  metro**. O cajado enche o quadrado; os outros props ocupam de 20 % a 95 % dele.
- Para uma textura repetível com ladrilho de `escala_m` metros, use a escala de
  Mapping `1 / (1,033 × escala_m)`. Exemplo: veio com ladrilho de 10 cm → escala
  9,7.

## Acabamento (normais)
- Chanfro: Bevel com `harden_normals`, perfil 0,7 e Arc miter, em:
  - tábuas do livro (3,5 mm, 2 segmentos);
  - cantoneiras (0,9 mm);
  - dobras, trinco e grampo (0,7–1,2 mm).
- Lábios em perfil de torno, que já é chanfrado: ponteira, sino, aro do tinteiro e
  cravos.
- `shade_auto_smooth` (Smooth by Angle) em cada peça, com o ângulo de acordo com a
  superfície: 35–40° no que é duro e 80° em contas e almas.
- Crânios, vértebras, sacro e falanges **não** passam por aí: a normal de cada canto vem do
  gradiente do campo (`normais_do_campo`). É ela que deixa a borda da órbita viva e a
  calota lisa com poucos triângulos. Não recalcule as normais dessas peças.
- Weighted Normal (`FACE_AREA`, `keep_sharp`, influência de face) nas peças duras.
- Tudo é aplicado na malha antes do `prender`, porque o `.glb` do personagem exporta
  sem aplicar modificadores. Não há `use_auto_smooth`.

## Materiais
Só a paleta e as variantes `"<cor>__<superficie>"` do `design.json`. Cada variante é
criada como cópia exata da cor-base (mesmo hex e mesma rugosidade), para o Artista de
materiais aplicar a textura certa:

| Variante | Onde |
|---|---|
| `tinta_preta__madeira` | haste |
| `tinta_preta__couro` | amarras, capa do livro, tira do tinteiro |
| `tinta_preta__chifre` | chifre do tinteiro |
| `osso__pergaminho` | miolo do livro |
| `osso__pena` | pena |
| `cinza_mortalha__corda` | arreio e cordão do crânio do peregrino, pontos de costura e medula da coluna, cordões da franja |
| `tinta_preta` | fundo das órbitas e do nariz dos dois crânios e dos forames do sacro |

Usam a cor-base `osso` (crânios, coluna, franja e rosário), `ferro`, `espectral` e
`vermelho_rubrica`. O inspetor confere as 16 cores: todas batem com a paleta.

**Desgaste (para o Artista de materiais):**
- polido na pega da haste, de z ≈ -0,07 a +0,07 no referencial do cajado;
- gasto e com lama na base da ponteira;
- couro gasto até a madeira nos cantos e na lombada do livro;
- ferrugem nas juntas dos elos e polido onde a corrente roça as argolas;
- escorrido de tinta na borda do chifre;
- terra nas suturas do crânio do peregrino.

## Para o Animador
- `PR.SEC` traz as âncoras medidas das cadeias, com os nomes das constantes do `animacao.py`.
  A `sec_corrente_1` nasce no meio das duas argolas e a `sec_corrente_2` termina na argola do livro.
- O `sec_cranio_1` ficou **sem vértices**: o crânio anda com a saia onde encosta. Pode sair.
- O livro anda 70% com a saia e 30% com a mola (`MOLA_LIVRO`, em `montar`). Só na mola ele se
  afastava 5 cm da saia no `idle-loop` e jogava uns 30° no `walk-loop`.
- No `run-loop` o livro e o tinteiro ainda entram na saia, e a alma encosta na roupa.

## Pontos fracos e dúvidas
1. **Ponta curta da corda** (Modelador): termina em cima do tinteiro (folga de 0 mm; a
   especificação pede 20). Ela deveria descer rente à ponta longa, entre −36° e −43°.
2. **Pregas fundas da saia nova:** o livro e o crânio encostam na crista, então ficam 8 a 10 cm à
   frente das argolas. Pano comprimido atrás do livro resolveria melhor do que afastar a peça.
3. **De perto, a vértebra é uma peça de ~100 triângulos** e o contorno mostra facetas. Poros,
   suturas e oclusão nos vãos dependem do setor de Materiais.
4. **A coluna se deforma um pouco** com o pano na cintura, porque os pesos são por vértice. Com
   pesos rígidos a base se afastava até 10 mm do pano.
5. **Manga esquerda no `run-loop`:** passa por dentro das costas e por cima da coluna (animação).
