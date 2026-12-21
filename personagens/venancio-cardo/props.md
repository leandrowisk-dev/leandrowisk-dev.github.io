# Venâncio Cardo: props

Setor **Props**, primeira rodada (render **#11**, `.iteracoes/011.png`, 2026-12-21).
Antes, os props eram modelados dentro do `modelo.py`. Agora cada um é uma função de
`props.py` que constrói o prop no referencial dele (origem na pega ou no ponto de
fixação, +Z ao longo do comprimento, -Y para a frente). `props.montar()` calcula as
posições a partir do corpo e da roupa atuais e prende cada malha no osso com `prender`.
O `modelo.py` só chama `montar()`, no bloco "Props".

- Regerar o personagem: `python3 personagens/venancio-cardo/modelo.py`. Isso
  também regrava `props/*.glb`.
- Conferir: `python3 estudio/inspecionar_glb.py personagens/venancio-cardo` dá
  `"problemas": []`.
- Ver as posições e as folgas no log: linhas `[venancio] props: ...`.

**Rodada da pega (render #13, `.iteracoes/013.png`).** A pega do cajado agora é
ancorada no osso `RightHand`, e não mais nas juntas do médio. A haste recuou 5,7 mm da
palma, e os dedos e o polegar foram ajustados dentro da margem do design. O plano B
(Ø 34 mm) não foi preciso. Detalhes na seção "Pega do cajado (render #13)".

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

## Resumo

| | Antes (#9) | Depois (#11) |
|---|---|---|
| Triângulos dos props | 17 160 | **13 800** |
| Malhas dos props | 23 | **12** |
| Triângulos do personagem | 88 854 | **85 494** (limite 100 000) |
| Malhas do personagem | 44 | **33** |
| Materiais | os 10 da paleta | os 10 da paleta + 6 variantes de superfície do design (mesma cor) |

## Props → malhas → osso → triângulos

As peças rígidas do mesmo prop e do mesmo osso ficam numa malha só, com um
material por face. A campainha e a corrente têm malha própria porque vão ganhar
cadeia de ossos (ver "Para o Animador"). Cada malha leva o nome da peça principal do
design. As outras peças que ela contém estão na coluna "Peças do design" e na
propriedade `pecas` do objeto.

| Prop | Malha | Peças do design (material) | Osso | Triângulos |
|---|---|---|---|---|
| Cajado | `cajado_haste` | cajado_haste (`tinta_preta__madeira` 888), cajado_ponteira + 2 cravos + arame (`ferro` 548), cajado_amarras (`tinta_preta__couro` 720), cranio_abade com mandíbula e dentes (`osso` 1 910), cranio_abade_orbitas (`espectral` 200) | RightHand | 4 266 |
| Campainha | `campainha` | argola de arame sob o queixo, 2 elos, asa, sino e badalo (`ferro`) | RightHand | 864 |
| Livro dos Defuntos | `livro_capa` | livro_capa: tábuas e lombada com 2 nervos (`tinta_preta__couro` 388); livro_miolo (`osso__pergaminho` 38); livro_cantoneiras: 4 cantoneiras com dobra e 3 cravos cada, 2 tiras na lombada, fecho em U com trinco e pino, grampo e argola da corrente (`ferro` 1 356); livro_runa + livro_luz_folhas (`espectral` 492); livro_fita (`vermelho_rubrica` 60) | Hips | 2 334 |
| Corrente | `corrente` | 10 elos do cinto à argola + toco de 2 elos pendurado na argola, o último partido (`ferro`) | Hips | 936 |
| Tinteiro | `tinteiro_chifre` | tinteiro_chifre: chifre e borda (`tinta_preta__chifre` 348); aro e orelha (`ferro` 136); tira (`tinta_preta__couro` 124); tinteiro_luz (`espectral` 60); pena (`osso__pena` 124) | Hips | 792 |
| Crânio do peregrino | `cranio_cinto` | crânio sem mandíbula (`osso` 716); arreio e cordão (`cinza_mortalha__corda` 362) | Hips | 1 078 |
| Rosário | `rosario` | 2 voltas de 16 contas (contas e falanges), fio com 12 contas, 6 vértebras e falange final (`osso`) | LeftHand | 2 088 |
| Almas | `alma_chamada` / `alma_ombro` / `alma_cranio` / `alma_chao` / `alma_baixa` | chamas (`espectral`) | LeftHand / Spine2 / Head / Hips / Hips | 298 / 298 / 250 / 298 / 298 |
| **Total** | 12 malhas | | | **13 800** |

Faixas do guia: o cajado (4,3 mil; 5,1 mil com a campainha) fica dentro de 3–8 mil.
O livro (2,3 mil) e o rosário (2,1 mil) ficam dentro de 0,5–3 mil. A corrente (0,9
mil) fica abaixo de 1,5 mil.

## Dimensões reais (m) e referências

| Prop | Medidas | Referência |
|---|---|---|
| Cajado | 2,015 do chão ao topo do crânio na pose. Haste de freixo de ~1,88 m: o topo fica dentro do forame magno, e o trecho visível vai até ~1,84 m. Ø 37 mm na base e na pega, 41 mm no topo, com 3 nós laterais. Ponteira de 6,6 cm (Ø 45–48 mm, com lábio). | Cajado de caminhada: 1,6–2,0 m, cabo de 25–40 mm. Passa ~25 cm da ponta do capuz, como o design pede. |
| Crânio do abade | 0,20 × 0,14 × 0,18 (altura com mandíbula × largura × profundidade), boca entreaberta 8 mm, centro a 1,908 m na pose | Crânio adulto |
| Amarras | tira de couro de 14,5 × 2,8 mm com 5 voltas em hélice (8,8 cm) e ponta solta; 2 tiras pelas têmporas até a calota; arame de Ø 2,6 mm com 3 voltas, mais 2 amarrilhos da mandíbula ao arco zigomático | — |
| Campainha | 14,7 cm da argola à boca. O sino tem 9,25 cm de altura, Ø 9,3 cm na boca e 6,2 cm no ombro, com lábio grosso. 2 elos de ~2,9 cm e badalo de Ø 1,9 cm. | Sino de mão do V&A O127696: 12–14 cm e Ø ~9,4 cm |
| Livro | 0,20 × 0,28 × 0,09 (largura × altura × espessura, como no design). Tábuas de 1,5 cm, cantoneiras de 4,8 cm, fecho de 2,2 cm e runa de Ø 7,4 cm com traço de ~5 mm e relevo de ~1,3 mm. Fita de 20 mm × 1,5 mm × 0,19 m. | Códice grande: Codex Calixtinus, 30 × 22 cm |
| Corrente | elos de ~4,0 × 3,2 cm, arame de Ø 7,2 mm; o ponto mais baixo fica em z = 0,888 m | Corrente de biblioteca |
| Tinteiro | Chifre com ~15 cm de curva e boca de Ø 6,2 cm, aro de ferro de 2,3 cm e tira de 13 × 2,4 mm. A pena tem 22 cm: vexilo de 1,35 cm de um lado e 0,65 cm do outro, com 3 falhas nas barbas. | Pena de ganso de copista |
| Crânio do peregrino | escala 0,60: ~0,12 × 0,085 × 0,11 m (altura × largura × profundidade, sem mandíbula); cordão de Ø 6,6 mm e 15,5 cm | Design: ~0,13 × 0,10 |
| Rosário | Contas de Ø 11–12 mm e falanges de 1,5 cm. Voltas de ~9,4 × 6,4 e 10 × 7 cm. Fio de 0,28 m com falange final de 4,9 cm. | Design: contas de ~1,2 cm e fio de ~0,30 m |
| Almas | 0,14 (chamada), 0,09 (ombro), 0,07 (crânio), 0,10 (chão) e 0,08 m (baixa) | Design |

## Posições finais

Os props do quadril são presos em Hips, que não gira na pose de apresentação. Por isso
a posição deles é a mesma no descanso e na pose. Os da mão foram modelados na pose e
levados ao descanso pela inversa do osso.

| Peça | Posição final | No design.json hoje |
|---|---|---|
| Livro: centro | **(0,314, -0,037, 0,78)**, girado +72° em Z e -8° em X, a 7 mm da saia (folga medida até a malha: 1,2 cm) | (0,23, -0,01, 0,78) fica dentro da saia |
| Livro: argola da corrente (origem do prop) | (0,310, -0,104, 0,934) | — |
| Corrente | do cinto em **(0,148, -0,151, 0,986)**, a 52° no anel, até a argola do livro em (0,309, -0,104, 0,941); ponto mais baixo em z = 0,888 | igual |
| Tinteiro: boca | **(-0,195, -0,138, 0,962)**, a ~-62° no anel do cinto. A tira dobra no cinto em (-0,161, -0,120, 1,012). | (-0,16, -0,12, 0,96) e ~-50° ficam dentro da saia/estola |
| Pena | sobe da boca 15° para fora e 10° para a frente; o vexilo fica de face para a frente | igual |
| Crânio do peregrino: centro | **(-0,293, -0,055, 0,82)**. A face fica virada 45° da lateral (-86°) para a frente, com a têmpora encostada no quadril a ~5 mm da saia. | (-0,22, -0,03, 0,84) fica dentro do quadril |
| Crânio do peregrino: nó no cinto | (-0,210, -0,050, 0,994). O cordão de 15,5 cm cai **12° da vertical** (3,4 cm de desvio). | cordão de ~8 cm na vertical |
| Cajado: centro do punho (pega) | **(-0,4444, -0,2397, 1,1558)** na pose (#13), ancorada em `RightHand`; eixo (-0,0145, -0,0177, 0,9997), ou seja, 1,3° da vertical | (-0,458, -0,225, 1,156) (valor do #11) |
| Cajado: ponteira / topo da haste / centro do crânio / topo do crânio | z = 0 / 1,82 visível / 1,908 / 2,015 (na pose) | igual |
| Campainha: argola de suspensão | (-0,454, -0,326, 1,79) na pose (#13); boca do sino em z ≈ 1,64 | "boca em ~1,70 m" |
| Alma do chamado | (0,602, -0,535, 1,066) na pose: 27 cm abaixo da palma, 2 cm à frente dela e 4 cm para o lado dos dedos | "~20 cm abaixo da palma" |
| Almas do ombro / do crânio / do chão / baixa | (0,38, 0,15, 1,58) e (-0,22, -0,05, 1,95) na pose; (0,30, -0,45, 0,17) e (-0,30, 0,25, 0,46) | iguais às do modelo #9 |

Folgas medidas (log `folgas_m`):
- sino × haste: 1,2 cm;
- fio do rosário × alma do chamado: 3,4 cm (era ~1,5 cm);
- tinteiro × crânio do peregrino: 5,6 cm;
- pena × antebraço direito na pose: 3,3 cm (era 7 cm, porque agora o vexilo fica de face);
- livro × saia: 1,2 cm.

## Referencial de cada prop e `.glb` avulsos (`props/`)

Os avulsos não têm esqueleto, mantêm os mesmos materiais e as normais (Bevel e
Weighted Normal aplicados) e têm a origem no ponto abaixo. Eixos no Blender (Z para
cima). No glTF o exportador converte para Y para cima.

| Arquivo | Conteúdo | Origem | Triângulos |
|---|---|---|---|
| `props/cajado.glb` | `cajado_haste` + `campainha` pendurada | centro do punho fechado; +Z = haste para cima, -Y = para onde o crânio olha | 5 130 |
| `props/campainha.glb` | campainha | argola de suspensão; pende em -Z | 864 |
| `props/livro.glb` | livro | argola da corrente (topo da capa da frente, junto à lombada); +Z = altura, -Y = capa da frente | 2 334 |
| `props/corrente.glb` | corrente | ponto do cinto | 936 |
| `props/tinteiro.glb` | tinteiro + pena | dobra da tira no cinto; -Y = para fora do corpo | 792 |
| `props/cranio_cinto.glb` | crânio + arreio + cordão | nó no cinto | 1 078 |
| `props/rosario.glb` | rosário | centro do punho esquerdo | 2 088 |
| `props/almas.glb` | as 5 almas, lado a lado a cada 15 cm | base de cada chama | 1 442 |

**Transformação do referencial do prop para o descanso (T-pose), em coordenadas do
mundo no Blender** (log `origens_descanso`):

| Malha | Osso | Posição | Rotação XYZ (graus) |
|---|---|---|---|
| cajado_haste | RightHand | (-0,7576, -0,0273, 1,3447) | (90,0, 43,25, 0,0) |
| campainha | RightHand | (-0,8093, -0,6629, 1,2897) | (89,76, 43,25, 1,14) |
| rosario | LeftHand | (0,6866, -0,0157, 1,3786) | (90,0, 90,0, 0,0) |
| livro_capa | Hips | (0,3097, -0,1042, 0,9338) | (-8,0, 0,0, 72,0) |
| corrente | Hips | (0,1479, -0,1505, 0,9860) | (0, 0, 0) |
| tinteiro_chifre | Hips | (-0,1614, -0,1203, 1,0123) | (0, 0, -62,16) |
| cranio_cinto | Hips | (-0,2096, -0,0497, 0,9940) | (0, 0, -86,0) |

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
  sem ilhas sobrepostas (conferido com `uv.select_overlap` nos 8 `.glb`: 0 faces) e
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
  superfície: 35–40° no que é duro e 70–80° no orgânico (crânios, almas, contas).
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
| `cinza_mortalha__corda` | arreio e cordão do crânio do peregrino |

Usam a cor-base `osso` (crânios e rosário), `ferro`, `espectral` e
`vermelho_rubrica`. O inspetor confere as 16 cores: todas batem com a paleta.

**Desgaste (para o Artista de materiais):**
- polido na pega da haste, de z ≈ -0,07 a +0,07 no referencial do cajado;
- gasto e com lama na base da ponteira;
- couro gasto até a madeira nos cantos e na lombada do livro;
- ferrugem nas juntas dos elos e polido onde a corrente roça o cinto;
- escorrido de tinta na borda do chifre;
- terra nas suturas do crânio do peregrino.

## Decisões e simplificações
1. **Pega (#13).** A pega ficou ancorada em `RightHand` e a haste mantém **Ø 37 mm**.
   Dedos e polegar fecham dentro da tolerância do design (ver "Pega do cajado").
   - Simplificação: o polegar dá a volta pela frente e encosta na madeira, mas não
     deita *por cima* do indicador; a ponta para a ~18 mm dele.
   - Fechar mais o polegar o afunda na madeira (ver dúvida 1).
   - Nos closes a −30° e +30° a mão lê fechada, sem dedo atravessando nem vão.
2. **Crânio do peregrino.** Desceu para z = 0,82 e ficou meio de lado, com a face a
   45° da lateral para a frente. O cordão prende no arreio, do lado de dentro e de
   cima, e cai do nó **12° da vertical**. Antes eram 19°; com o crânio no lugar
   antigo e o cordão no alto da calota, seriam 34°.
   - O cordão ficou mais longo que no design: 15,5 cm contra ~8 cm. Com 8 cm, o
     crânio teria de ficar onde a saia abre e o cordão sairia inclinado.
   - Ele pende de um arreio de cordão (volta na testa + arco sobre a calota), sem
     furo no osso.
3. **Campainha.** Pende de uma argola de arame presa sob o queixo, ~2,5 cm à frente
   dele. Na posição antiga, o sino (Ø 9,3 cm) atravessava a haste. Agora ele fica a
   1,2 cm dela e cai na vertical na pose. A boca ficou em ~1,64 m; o design pede
   ~1,70 m (ver dúvida 3).
4. **Livro.**
   - A argola da corrente fica no topo da capa da frente, junto à lombada.
   - O "elo partido" é um toco de 2 elos que pende dessa argola: o pedaço da
     corrente da estante que ficou no livro.
   - A luz das folhas segue a borda côncava do miolo, mas essa borda fica virada
     para trás (+72°). No preview veem-se a runa, a lombada com as tiras de ferro e a
     fita; a luz das folhas aparece de lado e de trás.
5. **Tinteiro.**
   - A tira de couro dobra por cima da corda do cinto e desce até uma orelha do aro.
   - Na dobra a tira encosta na estola: folga de -0,7 mm, intencional, porque fica
     presa por baixo da corda.
   - A pena ficou com o vexilo de face para a frente: antes ele aparecia de lado,
     como uma linha.
6. **Fita.** Ficou com 20 × 1,5 mm (o design diz 25 × 4 mm). A seda real é fina, e a
   largura ainda lê de frente.
7. **Rosário.** Manteve as voltas do modelo #9. O fio agora cai pela gravidade,
   reto, com uma leve barriga.
8. **Almas.** Ficaram com menos lados (8 na gota, 6 nas línguas e 5 no rastro), nas
   mesmas posições. Só a alma do chamado foi 4 cm para o lado dos dedos, para não
   encostar no fio do rosário.
9. **Removidos do `modelo.py`:** os utilitários `cranio()` e `chama()`, que
   passaram para `props.py`. Nada no corpo nem nas roupas mudou.

## Para o Animador (coisas penduradas)
Tudo continua preso com `prender` (rígido), como o setor Props combinou com o
Diretor. Para balançar na engine, as cadeias de ossos sugeridas são estas
(coordenadas de descanso, filhas de Hips ou RightHand):

| Prop | Cadeia | Topo → base | Período (2π√(L/g)) |
|---|---|---|---|
| Corrente | `corrente_01..03` | cinto (0,148, -0,151, 0,986) → argola do livro (0,310, -0,104, 0,934); o livro e a fita vão 100 % no último osso | ~0,8 s |
| Campainha | `campainha_01..02` | argola de suspensão → boca do sino (14,7 cm, eixo -Z do prop) | ~0,77 s |
| Crânio do peregrino | `cranio_cinto_01..02` | nó (-0,210, -0,050, 0,994) → centro do crânio (-0,293, -0,055, 0,82); o crânio vai no último osso | ~0,85 s |
| Rosário (fio) | `rosario_01..03` | do punho até a falange final (0,28 m) | ~1,1 s |
| Fita do livro | `livro_fita_01..02` | da borda de baixo do livro até a ponta (0,19 m) | leve, atrasa mais |

A campainha e a corrente já estão em malhas próprias, sem separar faces. Para o
rosário e o livro, pese por posição: o fio é a parte abaixo das voltas do punho, e a
fita é a parte de material `vermelho_rubrica`.

## Dúvidas para o Diretor
1. **Pega (Designer).** Fechou no #13 com Ø 37 mm. Ficam duas pendências:
   - **Polegar por cima do indicador:** dentro de ±10° por eixo, a ponta do polegar
     para a ~18 mm do indicador. Mais Z leva a ponta até ele, mas afunda as falanges 2
     e 3 de 9 a 15 mm na madeira. Aceitar como está ou dar outra combinação de eixos
     ao polegar no design.
   - **Coordenada da pega no `design.json`:** ainda está o valor do #11. O do #13 é
     (-0,4444, -0,2397, 1,1558) na pose.
2. **Crânio do peregrino (Designer).** Aceitar o centro (-0,293, -0,055, 0,82), o
   cordão de 15,5 cm a 12° e a face a 45° no `design.json`? Com o cordão curto
   (8 cm), ele não cai na vertical, por causa do quadril.
3. **Campainha (Designer).** A boca do sino ficou em ~1,64 m (design: ~1,70 m).
   Subir 6 cm pede 1 elo a menos, e aí o sino quase encosta no queixo, ou um sino
   menor.
4. **Tinteiro (Designer).** A boca fica a ~-62° no anel do cinto (design: ~-50°),
   na mesma posição do modelo #9.
5. **`modelo.md` (Modelador).** A tabela "Peças" ainda lista as malhas antigas
   separadas (livro em 6 malhas, cajado em 6, tinteiro em 3). Hoje são as 12 malhas
   da tabela acima.
6. **rig_teste.** O problema da haste passando atrás do capuz com o braço acima da
   cabeça continua (modelo.md, rodada 3, item 4). Isso é do Animador: ajuste do
   punho ou IK no cajado.
