# Venâncio Cardo: modelo 3D

Humano realista riggado: corpo MakeHuman com esqueleto Mixamo de 52 ossos em
T-pose, roupas em casca/vestir, **pano simulado** (saia, escapulário, mozeta,
capuz, cauda, manga esquerda) lido de `pano/*.npz` e props rígidos 100% no osso.

- Gerar: `python3 personagens/venancio-cardo/modelo.py` (≈1 min 45 s, Cycles CPU,
  com o Animador e as exportações).
- Ressimular o pano (offline, só quando corpo, túnica ou o código do pano mudar):
  `python3 personagens/venancio-cardo/simular_pano.py` (≈4 min 10 s) ou só
  algumas peças: `... simular_pano.py capuz cauda` (as outras são lidas do `.npz`).

Arquivos: `venancio-cardo.glb` (web, Godot), `venancio-cardo.fbx` (Unity, com os
ossos `sec_`), **`venancio-cardo_mixamo.fbx` (o arquivo certo para o Mixamo: só os
52 ossos)**, `tpose.png`, `preview.png`, `silhueta.png`, `rig_teste.png`.

Versão atual: **integração do pano simulado + design v2** (escapulário no lugar da
estola, manga direita curta com faixa, nó do cinto a −40°, capuz com aba e cauda).

## Inspeção (`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`)
| Item | antes (#12/#13) | **agora (pano integrado)** |
|---|---|---|
| problemas | `[]` | **`[]`** |
| altura do corpo (T-pose) | 1,72 m | **1,72 m** (alvo 1,72 m) |
| triângulos | 64 142 | **64 400** (meta do Diretor ≤ 70 000 com 2 500 reservados ao Props: 66 900) |
| malhas | 5 | 5 (`corpo`, `roupa`, `cajado`, `acessorios`, `almas`) |
| ossos no `.glb` | 52 + 37 `sec_` | 89 (52 Mixamo + 37 `sec_`); `_mixamo.fbx` com 52 |
| influências por vértice | máx. 4 | máx. 4 |
| vértices sem peso | 0 | 0 |
| `.glb` | — | 12,4 MB (com as texturas) |

## Pano simulado
Técnicas da referência (Templário do zero), aplicadas onde fazem sentido no
necromante (nada de cota de malha ou peças do templário, só o método):

- **Cadeia de dentro para fora** (`simular_pano.py`): monta corpo, túnica justa
  (4,5 mm), manga direita e meias exatamente como o `modelo.py` (`simular_pano.base`,
  a mesma função) e simula saia → escapulário → mozeta → capuz (casca procedural)
  → cauda → manga esquerda. Cada peça colide com o corpo e com as camadas de baixo.
- **Assentamento**: tubo/faixa paramétrico denso, pinos só onde o pano se prende,
  freio de ar no último terço (o pano para de balançar, a forma fica), depois
  reamostragem numa malha leve com linhas exatas nas bordas.
- **Pano fino**: Solidify de 2,5–3,5 mm em todas as peças (nada de 14–20 mm), avesso
  com material próprio (`habito__avesso`, `cinza_mortalha__avesso`, forro `tinta_preta`
  no capuz) e parede só na beirada.
- **Debrum** (beirada virada) nas barras e aberturas (barra da saia, da mozeta, boca
  da manga esquerda, abertura do rosto, contorno do escapulário): relevo
  `4,5 mm·exp(−(d/5 mm)²)` pela normal da folha de fora e **sulco de pesponto** de
  −1 mm a ~1,6 cm da borda, com linhas de malha a 4, 9 e 16 mm da borda. Os cortes
  ficam crus. No capuz o relevo é ×1,25: é o **rolo da aba**.
- **Costura do meio das costas**: vinco de 2 mm na saia e no painel de trás do
  escapulário.
- **Sombreamento**: liso com quinas marcadas acima de 45° (`set_sharp_from_angle`),
  Laplaciano leve só nas faces de dentro antes da espessura; sem subdivisão nem
  ruído.
- **UV em metros**: UV0 = `pano_m` (metros ao longo da linha e da coluna). Atributos
  de vértice para o Materiais e o Animador: `pano_st` (s, t), `pano_m`, `pano_perim`,
  `pano_borda` (distância à beirada com debrum), `pano_barra` (saia: distância à
  barra) e, por face, `pano_folha` (0 fora, 1 avesso, 2 parede).
- **Hash**: `pano/receita.json` guarda os parâmetros, as medidas e o hash de
  (corpo, túnica, manga direita, meias, `simular_pano.py`, `estudio/pano.py`). O
  `modelo.py` só lê os `.npz`; se o hash não bate, ele avisa para ressimular.
- Biblioteca reutilizável: `estudio/pano.py` (tubo paramétrico, cortes,
  reamostragem, projeção para fora, embolo, penetração, perna fora, espessura com
  avesso e debrum, gravação/leitura `.npz`).

Arquivos versionados em `pano/` (351 kB): `habito_saia.npz` 114 kB,
`mozeta.npz` 95 kB, `escapulario.npz` 64 kB, `capuz.npz` 40 kB,
`manga_esquerda.npz` 27 kB, `cauda.npz` 11 kB, `receita.json`,
`ancoras_props.json` (escrito pelo `modelo.py`), `medidas_animacao.json`
(perna fora em walk/run, escrito pelo `modelo.py`).

### Medidas (receita.json, T-pose)
| Peça | embolo (dot<0 / dot<0,5) | penetração folha de fora: pior mm (nº dentro) | avesso: pior mm (nº) | mov. último quadro | tris | sim |
|---|---|---|---|---|---|---|
| habito_saia | 0,13% / 3,9% | corpo +12,1 (0), túnica +8,2 (0), meias +10,0 (0) | túnica +4,8 (0), meias +6,8 (0) | 3,5 mm | 6 168 | 107 s |
| escapulário | 0% / 0% | corpo +10,5, túnica +8,9, saia +9,0, corda +9,0 (0) | túnica +5,9, saia +4,9 (0) | 0,13 mm | 4 012 | 22 s |
| mozeta | 0% / 0,6% | corpo +19,2, túnica +12,3, escapulário +0,4 (0) | túnica +9,9, escapulário +4,6 (0) | 0,33 mm | 5 556 | 102 s |
| capuz | 0,66% / 1,1% | corpo +7,7, mozeta +4,9 (0) | corpo −9,9 (2), mozeta +0,3 (0) | — (casca) | 4 616 | 0,2 s |
| cauda | n/a (tubo) | corpo +32, mozeta +3,3, capuz +1,4 (0; raiz afundada de propósito) | — | — (procedural) | 876 | 0,1 s |
| manga_esquerda | 0% / 0% | corpo +16,1, túnica +13,4 (0) | túnica +10,4 (0) | 0,24 mm | 1 636 | 17 s |

Formas medidas: saia com barra de **0,687 m** de largura, cós 0,31 m, barra
z 0,045 (frente) / 0,028 (costas); escapulário com barra z 0,439 (frente) / 0,221
(costas), 0 vértices dentro da túnica; mozeta 0,611 m de largura, ponta da frente
z 1,269, costas 1,211, 2 cortes só atrás; capuz com ápice z 1,782 e aba até
y −0,247; cauda de 0,44 m, da ponta da ogiva (0; 0,112; 1,724) até z 1,296;
manga esquerda até z 1,049 (28 cm abaixo do antebraço, z 1,38).

### Perna fora da saia (tolerância zero) — `pano/medidas_animacao.json`
Teste por raio do eixo do quadril para fora, nos pontos das meias a ≤ 4 cm da folha
de fora da saia; abaixo da barra + 3 cm não conta.
| Pose | resultado |
|---|---|
| T-pose | **0 pontos** |
| walk-loop (37 quadros) | **perna fora em todos os quadros**: pior quadro 24 com 73 pontos (até 39 mm), sobretudo atrás à direita (−120°/−150°, z 0,1–0,4: canela de trás) |
| run-loop (21 quadros) | **perna fora em todos os quadros**: pior quadro 6 com 179 pontos, coxa da frente (+30°, z 0,5–0,8) e canela de trás |

Isso acontece na faixa que os `sec_barra` do Animador controlam (abaixo de 0,80 m
a saia segue as molas, não a perna). As cápsulas de colisão das molas
(coxa 0,10 m, canela 0,078 m) foram medidas na saia antiga, afastada 2,8 cm; a
saia nova fica a 2–4 cm das pernas e é mais fina. Ver "Pendências".

## Malhas
| Malha | Triângulos | Peças do design dentro dela | Como deforma |
|---|---|---|---|
| `corpo` | 15 548 | corpo, olhos, barba, veias, zonas de necrose e tinta | pesos MakeHuman; barba e veias com `vestir` |
| `roupa` | 35 680 | habito_saia 5 938, mozeta 5 556, habito_tronco 3 802, capuz (com a cauda) 3 284, cinto_corda 3 096, escapulario_costas 2 088, meias 1 902, escapulario_frente 1 840, capuz_forro 1 830, manga_esquerda 1 636, pes_panos + manga_direita + faixa_braco 4 708 | casca/`vestir`; saia com `pesos_saia`; ver "Peças" |
| `cajado` | 5 130 | cajado_haste, campainha | 100% `RightHand` |
| `acessorios` | 7 148 | livro, corrente, tinteiro, crânio do cinto, rosário | 100% no osso |
| `almas` | 894 | alma_chamada, alma_chao, alma_ombro (as 3 do design v2) | 100% no osso |

Cada malha tem o atributo de vértice **`peca`** (INT, POINT) e o mapa
id → nome em `ob["pecas"]` (JSON). Só existem no Blender durante o `modelo.py`.

```python
import json
ob = bpy.data.objects["roupa"]
ids = {nome: int(i) for i, nome in json.loads(ob["pecas"]).items()}
at = ob.data.attributes["peca"].data
saia = [v.index for v in ob.data.vertices if at[v.index].value == ids["habito_saia"]]
```

**UV:** o pano simulado tem UV0 em metros (`pano_m`), restaurado depois do
`materiais.py` (o `uv_mundo` dele não serve para pano caído). O resto da roupa
segue o `uv_mundo` do Materiais. Props: UV reempacotado, 600 px/m em 1024 px.

## Peças
| Peça (design) | Objeto | Técnica | Osso(s) |
|---|---|---|---|
| corpo, olhos | `corpo` | criar_humano (+ `simular_pano.ajustar_olhos`) | todos / Head |
| barba | `corpo` | casca 2 mm | Head |
| mao_direita_necrose, mao_direita_pontas, mao_esquerda_manchas | `corpo` | zonas de material | braço/dedos |
| veias_antebraco / veias_mao | `corpo` | tubos na pele; vestir | RightForeArm, RightHand |
| meias | `roupa` | casca 3,5 mm (base comum) | coxas, canelas |
| pes_panos | `roupa` | bota de pano + tiras; vestir | Foot, ToeBase, Leg |
| habito_tronco | `roupa` | casca 4,5 mm sem o braço direito, 2 alisamentos; antebraço esquerdo com folga até ~7 mm no punho | tronco, braço esquerdo |
| manga_direita | `roupa` | casca 5,5 mm até 4 cm acima do cotovelo, borda crua ±6 mm, 1 anel sobre a túnica | RightArm |
| faixa_braco | `roupa` (`cinza_mortalha`) | 2 cascas de 8,5 mm (6→4,2 e 3,7→2 cm acima do cotovelo) + nó e 2 pontas de ~5 cm (vestir) | RightArm, RightForeArm |
| habito_saia | `roupa` (`habito` / `habito__avesso`) | **simulada** (godê, 4 cortes reais atrás das pernas, debrum, vinco das costas); vestir + `pesos_saia` | Hips, UpLegs, Legs (+ `sec_barra`) |
| escapulario_frente / escapulario_costas | `roupa` (`tinta_preta`) | **simulado** numa faixa só, separado no ombro; acima da corda/cintura pesos do corpo, abaixo os da saia | Spine*, Hips, pernas (+ `sec_barra` abaixo de 0,80) |
| escapulario_coluna / escapulario_franja | — | **só âncoras** para o Props (`pano/ancoras_props.json` e `ctx["ancoras_escapulario"]`): 14 vértebras + sacro no meio do painel de trás, 5 falanges na barra da frente a cada 5,5 cm | — |
| cinto_corda | `roupa` | anel torcido por cima do escapulário na frente e por baixo dele nas costas; nó a −40°; ponta longa até z 0,62 com nó, curta (~22 cm) para −60°; vestir com os pesos da saia | Hips, pernas |
| mozeta | `roupa` (`cinza_mortalha__la` / `__avesso`) | **simulada**; vestir; Arm ≤ 30%; pesos suavizados | Spine2, Neck, clavículas (+ `sec_capa`) |
| capuz | `roupa` (`cinza_mortalha__la`) | **casca procedural** sobre a mozeta assentada (gota deitada com bico atrás, aba de 6 cm, abertura em superelipse, rolo da aba) + cauda (tubo achatado procedural); vestir; Arm→Shoulder | Head, Neck, Spine2 (+ `sec_capuz`) |
| capuz_forro | `roupa` (`tinta_preta`) | folha de dentro do capuz | idem |
| manga_esquerda | `roupa` (`habito` / `habito__avesso`) | **simulada** (pendente, 2 cortes); vestir; LeftHand→LeftForeArm | LeftArm, LeftForeArm |
| props (cajado, livro, corrente, tinteiro, crânio, rosário, almas) | `cajado`, `acessorios`, `almas` | props.py; 100% no osso | RightHand, Hips, LeftHand, Spine2 |

## Histórico: otimização (render #11 → #12)
Medido peça por peça antes de cortar (`modelo.py` imprime as duas contagens).

| Peça | #11 | #12 | O que foi feito |
|---|---|---|---|
| corpo + 3 cascas da mão | 15 976 + 4 232 | 14 300 | As cascas de necrose, pontas e manchas viraram **zonas de material** na própria pele (−3 malhas). Também saíram a pele dos pés dentro dos panos (fica só um remendo de sola de 4 mm, para a altura) e a pele que nenhuma câmera vê sob o capuz: nuca, alto e trás do crânio. O topo do crânio fica, pela altura. |
| capuz + capuz_forro | 7 376 + 3 560 | 4 830 | O forro entrou na mesma malha, como a face de dentro de um Solidify de 20 mm (lã a +16 mm e forro a −4 mm da superfície: as mesmas posições de antes). Saiu a casca interna do capuz, que ficava escondida atrás do forro. A resolução foi de 64 × 32 para 48 × 28 (a ponta e a abertura do rosto continuam iguais no render). |
| habito_saia | 8 448 | 6 144 | 22 → 16 anéis. As 96 colunas ficam, porque são elas que desenham os dentes da barra. |
| pes_panos | 8 172 | 4 044 | Decimate 0,45 na bota de voxel (antes do alisar) e tiras com 28 segmentos em vez de 40. |
| mozeta | 5 848 | 3 832 | Decimate 0,5 na casca, que herdava a densidade do MakeHuman, antes de criar as pontas. O sino, as 15 pontas e a borda ficam iguais. |
| habito_tronco | 4 510 | 4 154 | Faces escondidas sob a mozeta e o capuz (z > 1,33 m) |
| meias | 2 386 | 1 960 | Faces escondidas na coxa, dentro da saia (z > 0,74 m) |
| cinto_corda | 4 136 | 4 108 | Lado de dentro, encostado na saia |
| corrente | 936 | 856 | Não foi mexida: o props.py refez a corrente com 11 elos porque a saia mudou e o livro ficou a 9,5 mm dela |
| resto (props, almas, estola, mangas, ossos, barba, veias) | 19 914 | 19 914 | Sem mudança |
| **Total** | **85 494** | **64 142** | |

**Como é decidido o que não aparece (`faces_visiveis`):**
- para cada face candidata, lança raios em ~140 direções de câmera: todos os
  azimutes, elevação de −35° a +90°, até 72° da normal;
- testa 5 poses: T-pose, apresentação, rig_teste, andar com os braços baixos e a
  cabeça virada, e braços erguidos com a cabeça baixa e a perna levantada;
- só apaga a face se nenhuma pose deixa sair pelo menos 2 raios, e ainda
  preserva 2 anéis de margem.

Só entram nesse corte as regiões que **não balançam** com os ossos `sec_` do
Animador:
- a pele sob o capuz;
- a parede e o forro do capuz;
- o peito do hábito acima de 1,33 m;
- as meias acima de 0,74 m (a barra só balança abaixo do meio da coxa);
- o cinto e os ossos da estola.

A saia, a mozeta e as mangas ficam inteiras, porque a mola da engine as levanta.

**Não foi mexido:** rosto, mãos, olhos, props (só juntados e com o UV
reempacotado), barra serrilhada, pontas da mozeta e silhueta. Comparei a
silhueta, o preview e o rig_teste do #12 com o #11 lado a lado: o contorno é o
mesmo, e os olhos acesos continuam visíveis sob a aba.

## Pega do cajado (render #13, ajuste do setor Props)
Feito pelo Artista de props do começo ao fim (props.py + offsets do `modelo.py`), numa
regeneração só. Segue `pose_notas`, trecho "PEGA DO CAJADO".

**Ancoragem.** A pega não sai mais do círculo pelas juntas do médio. Ela é um ponto fixo
no espaço do osso `RightHand` (`props.PEGA_NO_OSSO = (-0,0339, 0,0890, 0,0116)` m, no
referencial do pose bone: −X = normal da palma, Y = ao longo da mão, Z = eixo da haste):
- partida: a pega real do #12, (-0,4483, -0,2355, 1,1558) na pose, levada para o osso;
- recuo de **5,7 mm** em −X (para longe da palma), até a palma dar **+0,5 mm**;
- pega final na pose: **(-0,4444, -0,2397, 1,1558)**; eixo (-0,0145, -0,0177, 0,9997),
  1,3° da vertical (igual ao #12);
- mexer nos dedos não move mais o cajado.

Obs.: a coordenada (-0,458, -0,225, 1,156) do `design.json` é a do #11 (dedos 55/65/40).
A pega real do #12 estava 9 mm ao lado dela.

**Haste:** sem mudança, Ø 37 mm na pega e 41 mm no topo. O plano B (Ø 34 mm) não foi preciso.

**Valores finais.** O `modelo.py` lê a pose do design e soma `AJUSTE_PEGA` (máx. ±5° por
falange, em Z) e `AJUSTE_POLEGAR` (máx. ±10° por eixo, XYZ). O código recusa ajuste maior.

| Dedo | Design (Z, falanges 1/2/3) | Ajuste | **Final** |
|---|---|---|---|
| indicador | 30/40/30 | +2/−5/−5 | **32/35/25** |
| médio | 32/45/32 | +5/+1/−3 | **37/46/29** |
| anelar | 34/44/25 | −3/−1/0 | **31/43/25** |
| mínimo | 20/25/30 | −3/−2/−1 | **17/23/29** |

| Polegar (XYZ) | Design | Ajuste | **Final** |
|---|---|---|---|
| Thumb1 | [-20, 0, 0] | (−10, 0, −10) | **[-30, 0, -10]** |
| Thumb2 | [0, 0, 0] | (0, 0, −10) | **[0, 0, -10]** |
| Thumb3 | [0, 0, 0] | (0, 0, −10) | **[0, 0, -10]** |

**Eixos do polegar.** Medidos no referencial da haste. O sinal de −20 em X está
certo: o polegar dá a volta pela frente, no sentido oposto ao dos dedos. Com +X ele
entra na madeira. Os efeitos de cada eixo:
- X negativo no Thumb1 afasta o polegar da madeira e o abaixa;
- **Z negativo** (Thumb1, 2 e 3) fecha o polegar em volta da haste e o abaixa em direção ao indicador;
- Y quase não muda nada.

Com [-20,0,0] puro, o polegar fica em pé ao lado da haste (ponta a −32° e 3 cm acima do
indicador). Com o ajuste, a ponta vai a −46° e desce até a altura da ponta do indicador.

**Folgas** (mm; negativo = dentro da madeira). Método do design:
- vértice a vértice, na pose de apresentação;
- pele + cascas temporárias da mão (`_tmp_necrose` a 1 mm e `_tmp_pontas` a 1,2 mm);
- só o trecho de ±7 cm do punho;
- contra a malha real da haste (BVH);
- vale o menor valor de cada região, com a região dada pelo osso dominante do vértice.

O `props.py` imprime estes números a cada regeneração (log `props: pega`, `folgas_mm` e
`folgas_pele_mm`).

| Região | #12 (mesmo método) | Design puro, haste já ancorada (+5,7 mm) | **Final #13** (pele + cascas) | Final #13, só pele |
|---|---|---|---|---|
| palma | −5,2 | +0,5 | **+0,5** ✔ (alvo 0 a +1) | +1,5 |
| indicador 1/2/3 | +0,4 / +0,2 / +0,3 | +5,3 / +1,9 / −2,1 | **+5,0 / +2,1 / −0,2** ✔ | +5,9 / +3,0 / +0,9 |
| médio 1/2/3 | −1,3 / +6,1 / +9,3 | +3,8 / +5,9 / +3,8 | **+3,8 / +1,8 / −0,4** ✔ | +4,7 / +2,7 / +0,8 |
| anelar 1/2/3 | −0,8 / −0,8 / +0,1 | +4,0 / −0,8 / −2,9 | **+4,7 / +1,9 / −0,2** ✔ | +5,7 / +2,8 / +1,0 |
| mínimo 1/2/3 | −5,8 / −13,2 / −15,7 | +2,3 / +0,1 / −3,1 | **+2,2 / +1,9 / −0,4** ✔ | +3,2 / +2,9 / +0,8 |
| polegar 1/2/3 | +15,3 / −11,5 / −17,6 | +21,6 / +2,5 / +0,9 | **+23,3 / +2,1 / +0,7** ✔ | +23,5 / +2,9 / +1,7 |

Leitura:
- **Nenhum vértice passa de 1 mm dentro da madeira.** O pior é −0,4 mm, nas cascas do
  médio e do mínimo. Na pele, que é o que vai para o `.glb`, nada fica dentro: o
  mínimo é +0,8 mm.
- **Os vãos ficam em no máximo 2,1 mm** nas polpas das falanges 2 e 3, na falange 3 do
  polegar e na palma. Medindo só a pele, o maior é 3,0 mm (indicador 2).
- A falange 1 dos dedos (2,2–5,0 mm) não tem limite de vão no design, e a base do
  polegar (23 mm, afastada como numa mão real) fica isenta.
- A numeração do #12 nesta tabela vem do mesmo método (BVH, ±7 cm). Ela dá cerca de
  1 mm a menos que a tabela antiga (palma −4,2 no #12 antigo, −5,2 aqui).

**A ordem do design** é a seguinte: primeiro o recuo da haste, depois abrir a falange 1
de quem entra e, por último, fechar a 2 e a 3 de quem tem vão.
- Anelar e mínimo seguiram a ordem: abriram a 1.
- No médio, fechar só a 2 deixava 4,4 mm de vão. Por isso ele fecha a 1 (+5), e a 3
  abre 3° para não entrar.
- O indicador não fecha com a ordem: abrir a 1 deixa a 2 com 3,8 mm. A única saída
  dentro de ±5° foi fechar a 1 (+2) e abrir a 2 e a 3 (−5/−5).

**Conferência visual.** Closes a −30° e +30° (`VENANCIO_RAPIDO`) mais 4 ângulos só da mão
e da haste. Os dedos fecham na haste sem vão visível e sem atravessar. O polegar dá a
volta pela frente, com a ponta ao lado da do indicador.

**O que não fechou.** O polegar não chega a ficar *deitado por cima* do indicador. A
ponta dele para ao lado da ponta do indicador, a ~18 mm dele (−46° contra −84° em volta
da haste). Ele encosta na madeira (+0,7 mm) e de fora lê como
"fechado na haste". Fechar mais o polegar o afunda na madeira antes de ele chegar ao
indicador (ver Dúvidas).

### Histórico: rodada de otimização (#12)
- No #12, a haste ia no centro do círculo pelas juntas do médio. Por isso abrir o médio
  movia a haste.
- Dedos finais do #12: indicador 30/40/30, médio 32/42/25, anelar 34/44/25, mínimo
  35/45/25 e polegar 0/0/0.
- Folgas na tabela da época: palma −4,2 e mínimo −4,9/−12,6/−15,1. O polegar ficava
  reto, dentro da haste (−10,8/−16,5).

## Histórico: pose de apresentação (corrigida no `design.json`, ver `pose_notas`)
- **Braço direito / cajado:** com `RightArm [0,0,58]` e `RightForeArm [70,0,0]` o eixo
  do punho ficava inclinado ~54° e a haste deitava. Uma busca numérica deu
  `RightArm [-10,50,75]`, `RightForeArm [100,0,0]` e `RightHand [0,28,0]`. Com isso a
  haste fica vertical (±1°) e os dedos fecham em volta dela (conferido em close).
- **Cabeça:** `Head -34`. Com -16 ou -20 a câmera do preview (12° de elevação) via só
  as pálpebras, e os olhos acesos sumiam. Agora o queixo fica projetado para a
  frente com o rosto quase na horizontal, olhando por baixo da aba.
- **Braço esquerdo:** `LeftArm [32,0,18]`. Com `[60,0,-22]` o braço ia para a câmera e
  sumia na silhueta de frente; com ele mais baixo, a alma ficava sobre a runa do
  livro. Agora o braço sai para o lado e para a frente na silhueta, e a alma fica
  acima do livro.
- **rig_teste:** usa a `POSE_TESTE` do estúdio com o punho direito pronado
  (`RightHand [0,-60,0]`). Com o cotovelo dobrado para cima, o crânio do cajado ficava
  na frente do rosto na câmera.

## Histórico: pedidos do Diretor (render #6)
1. **Livro:** ficou menor, hoje 0,20 × 0,28 × 0,09 m (largura × altura × espessura,
   medidas ratificadas no `design.json`). A capa está girada 72° para fora e o livro
   encosta na lateral da coxa esquerda, a 7 mm da saia.
2. **Olhos:** os globos ficaram 12% maiores e 1,5 mm mais à frente, e a emissão subiu
   de 6 para 16. Hoje o `modelo.py` lê o 16 de `materiais.olhos.emissao` no `design.json`. Agora são o ponto mais aceso do rosto e jogam luz
   verde-azulada nas pálpebras. Na vista 3/4 do preview só o olho direito aparece,
   porque a parede do capuz esconde o esquerdo. De frente (az 0–10°) aparecem os dois.
3. **Mão direita:** fecha na haste (conferido em close nas vistas de -30° e 30°).

## Histórico: rodada 3 (Revisor, render #9)
O `modelo.py` foi conferido contra o `design.json` ratificado:
- **Pose:** lida direto de `pose_apresentacao`, sem valores fixos no código. Os
  valores são Head -34, LeftArm [32,0,18], RightArm [-10,50,75], RightForeArm
  [100,0,0] e RightHand [0,28,0].
- **Emissão dos olhos:** 16, lida de `materiais.olhos.emissao`. O valor fixo no
  código foi removido.
- **Livro:** 0,20 × 0,28 × 0,09 m, girado +72° em Z e inclinado 8° em X, a 7 mm
  da saia. A runa manteve o tamanho anterior.
- **`cinto_corda`:** `vestir` com os pesos de `habito_saia`, como no design.

Ajustes desta rodada:
1. **`pes_panos`:** antes era uma casca de 6 mm que copiava os dedos, as unhas e
   os vãos, e as faixas de 2,5 mm mal apareciam. Agora a peça é feita em dois
   passos e lê como pano de mortalha enrolado:
   - **Bota de pano:** pega a pele dos pés até 16 cm de altura e fecha a boca.
     Depois infla 12 mm, refaz a malha em voxels de 9,5 mm, desinfla até 6 mm da
     pele, alisa e afasta. Isso funciona como um fechamento: enche os vãos entre
     os dedos e apaga as unhas, mas mantém o peito do pé, o calcanhar e o
     tornozelo.
   - **12 tiras de mortalha (6 por pé):** anéis inclinados que se cruzam no peito
     do pé, como uma atadura em oito. Cada tira tem 2,6 cm de largura e **5,5 mm
     de espessura**, com bordas retas, e acompanha a superfície da bota.

   A bota e as tiras formam uma malha só, riggada com `vestir` a partir dos pesos
   do corpo (Foot, ToeBase e Leg). A pele do peito do pé e dos dedos continua
   oculta, a sola fica rente ao chão e nenhuma pele aparece no preview nem no
   rig_teste. Isso inclui o pé levantado, com os dedos dobrados.
2. **`cranio_cinto`:** agora fica pendurado na lateral do quadril direito, com a
   face virada para fora e ~20° para a frente. O cordão prende na metade de cima
   do crânio, do lado do quadril, e **cai na vertical** por 11 cm. Ele desce
   rente à saia, que só se abre ~4 cm nesse trecho, e não há mais a "vareta"
   horizontal. Centro: (-0,299, -0,028, 0,84), ver dúvida 1.
3. **Tinteiro e pena:** saíram de trás do quadril para a frente-direita do
   cinto. A boca ficou em (-0,195, -0,138, 0,962), ver dúvida 2. A ponta do
   chifre desce e curva para a frente e para fora. A pena sobe quase vertical,
   15° para fora e 10° para a frente. O tinteiro aparece no preview, ao lado da
   mão do cajado. Folgas: 6 mm da saia e da estola, 7,8 cm do crânio pequeno e
   7 cm do antebraço direito na pose. Os dois objetos só foram reposicionados; o
   Artista de props vai refazê-los em `props.py`.
4. **rig_teste: cajado acima da cabeça.** Na pose exagerada, o braço direito
   sobe acima da cabeça. A haste (~1,9 m) passa então por trás do capuz e a
   ponta encosta na manga esquerda. A causa é o comprimento do cajado preso
   100% à mão direita, não os pesos. **Animações com o braço direito acima da
   cabeça (erguer o cajado, golpe por cima) vão pedir ajuste do punho**
   (`RightHand`), para a haste sair inclinada para fora e para trás, ou um IK ou
   ponto de pivô no cajado no motor. Em animações com o braço abaixo do ombro,
   como andar, idle e chamado, a haste não toca o corpo.

## Simplificações
- **Capuz e cauda não são simulados.** O capuz é uma casca procedural (alcance da
  cabeça + volume + ogiva baixa + bico atrás + aba) assentada sobre a mozeta
  simulada; a cauda é um tubo achatado que segue a regra do assentamento (só cai,
  nunca entra): reta no ar a partir da ponta da ogiva e deitada sobre a mozeta.
  Um pano preso por um ponto só dava uma tábua no ar.
- **O escapulário é preso** acima da corda (frente) e acima de z 1,10 (costas): no
  alto ele segue o envelope do corpo + 1,6 cm e só abaixo disso cai solto sobre a
  saia. Simulado inteiro, as beiradas viravam asas na cintura.
- A saia é simulada **sem cortes** e os 4 cortes abrem só na malha final (fendas de
  até 2×0,22% do perímetro na barra), para as abas não caírem para dentro.
- O avesso usa por enquanto a mesma textura do direito (`MAT.TEXTURAS.setdefault`
  em memória no `modelo.py`; `materiais.py` não mudou).
- Túnica, meias e manga direita continuam cascas sem espessura (justas).
- A mozeta tem uma prega vertical no meio da frente (sobra de pano da gola);
  lê como a carcela de uma mozeta e foi mantida.
- O `animacao.py` não mudou. No `modelo.py`, em memória, `ANIM._vertices_da_peca`
  aceita os nomes antigos: `estola_pontas` → `escapulario_frente`,
  `estola_ossos_pontas` → `escapulario_costas` (abaixo de 0,80 m seguem os
  `sec_barra`). Os 37 `sec_` continuam; os 41 do design v2 ficam com o Animador.
- O `props.py` ainda cria `alma_cranio` e `alma_baixa`; o `modelo.py` apaga as duas
  (fora do design v2) até o Props atualizar a lista.
- Faces que nenhuma câmera vê em 5 poses foram apagadas (pele sob a roupa, forro,
  escapulário sob a mozeta, avesso da saia acima de 0,82 m etc.).

## Pendências (para os setores)
- **Animador (perna fora em walk/run):** em T-pose a perna fica 0 mm fora, mas em
  `walk-loop` e `run-loop` todos os quadros têm pontos da meia fora da saia (pior:
  walk q24, 73 pontos; run q6, 179 pontos; até 39 mm). É a faixa dos `sec_barra`
  (z < 0,80). Sugestões: refazer as cápsulas para a saia nova (coxa ≥ 0,11 m,
  canela ≥ 0,09 m), mais colunas (8 → 12), colisão entre colunas vizinhas e
  menos atraso na mola de trás; os 41 ossos do design v2 (cauda 3, manga E 2,
  escapulário costas 3, capa 2). Os pesos da cauda hoje: Head → Neck → Spine2 por t.
  A medição roda sozinha no build (`pano/medidas_animacao.json`).
- **Props:** vértebras/sacro e falanges do escapulário a partir de
  `pano/ancoras_props.json` (ponto na face de fora + normal); reserva de ~2 500
  triângulos. Revisar crânio do cinto (ponta curta da corda vai para −60°), tinteiro
  e a corrente com o nó agora a −40°. Tirar `alma_cranio` e `alma_baixa`.
- **Materiais:** texturas próprias de `habito__avesso` e `cinza_mortalha__avesso`;
  usar `pano_borda` (debrum, pesponto), `pano_barra` (desgaste da barra) e o UV em
  metros do pano.
- **LODs, córnea/tearline e atlas de materiais**: como antes.

## Dúvidas para o Designer
1. **Cauda**: o design dá 32 cm com a ponta em z ≈ 1,30. Saindo da ponta de trás da
   ogiva (z 1,72), ela precisa de 44 cm para chegar lá. Mantive a ponta em 1,30.
2. **Largura da barra da saia**: 0,687 m (o design pede ~0,72 m). Mais largura pede
   mais pano no godê e deixa a barra mais longa atrás; deixei assim para não pisar.
3. **Fendas da saia vs. perna fora**: com tolerância zero, os cortes laterais foram
   para 112° e 248° (atrás das pernas). Em walk/run as fendas mostram a canela de vez
   em quando (131 pontos em walk, 45 em run, somados nos quadros; contados à
   parte da perna que fura o pano). Corte que abre no passo é de propósito ou não?
4. **Manga direita**: casca justa termina a 4 cm acima do cotovelo e a 2ª volta da
   faixa fica na pele, como pedido.

## Instruções de uso
O personagem sai em **5 malhas skinned** (`corpo`, `roupa`, `cajado`,
`acessorios`, `almas`) com um esqueleto só.
- **Godot 4:** importe o `.glb`. Em *Import → Skeleton3D → Retarget*, use
  `BoneMap` com `SkeletonProfileHumanoid` (reconhece os nomes `mixamorig:*`). Os
  `sec_` ficam fora do perfil e continuam animando o pano; as 11 ações vêm no `.glb`.
- **Unity:** importe o `venancio-cardo.fbx`; em *Rig*, *Animation Type = Humanoid*,
  *Avatar Definition = Create From This Model*. Ative *Emission* em `olhos` e
  `espectral`.
- **Mixamo:** envie o **`venancio-cardo_mixamo.fbx`** (só os 52 ossos Mixamo, com os
  pesos de antes dos `sec_`). O `venancio-cardo.fbx` tem os 89 ossos e o Mixamo
  não aceita os extras. Baixe as animações em FBX.
- **Web (three.js):** `GLTFLoader` + `AnimationMixer` (`SkinnedMesh`, 4 influências):
  ```js
  new GLTFLoader().load('venancio-cardo.glb', (g) => scene.add(g.scene));
  ```
  As partes emissivas usam `emissive`/`emissiveIntensity`; um `UnrealBloomPass`
  realça olhos e almas. `g.scene.getObjectByName('cajado')` acha o cajado.
