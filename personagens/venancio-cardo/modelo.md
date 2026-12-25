# Venâncio Cardo: modelo 3D

Humano realista riggado: corpo MakeHuman com esqueleto Mixamo de 52 ossos em
T-pose, roupas em casca/vestir, **pano com pregas desenhadas** (saia, escapulário,
manga esquerda, capuz + mozeta) lido de `pano/*.npz` e props rígidos 100% no osso.

- Gerar: `python3 personagens/venancio-cardo/modelo.py` (≈1 min 45 s, Cycles CPU,
  com o Animador e as exportações).
- Refazer o pano (offline, quando corpo, túnica ou o código do pano mudar):
  `python3 personagens/venancio-cardo/simular_pano.py` (≈5 s) ou só algumas peças:
  `... simular_pano.py escapulario`.
- Só o `.glb` com o idle, para comparar em pose: `VENANCIO_GLB=<arquivo> python3 .../modelo.py`
  (com `VENANCIO_PREGA=1` a prévia já escurece o vale com `pano_prega`).

Arquivos: `venancio-cardo.glb` (web, Godot), `venancio-cardo.fbx` (Unity, com os
ossos `sec_`), **`venancio-cardo_mixamo.fbx` (o arquivo certo para o Mixamo: só os
52 ossos)**, `tpose.png`, `preview.png`, `silhueta.png`, `rig_teste.png`.

Versão atual (22/12/2026): **capuz sem cauda, mozeta curta e sem almas**, sobre o **pano v3** (pregas desenhadas pelas fórmulas da referência, capuz e
mozeta num pano só, cintura justa para o cinto de couro da armadura v3).

## Inspeção (`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`)
| Item | valor |
|---|---|
| problemas | `[]` (nenhum) |
| altura do corpo (T-pose) | 1,72 m (alvo 1,72 m) |
| triângulos | 95 176 (limite do design, 100 000): roupa 41 355, corpo 15 288, cajado 14 309, armadura 11 949, acessórios 12 275 |
| malhas / ossos | 5 malhas; 91 ossos (52 Mixamo + 39 `sec_`) |
| influências / vértices sem peso | máx. 4 / 0 |

## Pano
**A prega é desenhada, não simulada** (`tecnicas-referencia.md` §0b). O Cloth saiu: ele
encolhia a barra e só trazia amassado. `simular_pano.py` constrói cada peça de dentro para
fora: raio medido do que está embaixo + folga, descendo só abre, pregas em cosseno com a
crista larga e o vale fechado.

| Peça | Construção | Números |
|---|---|---|
| `habito_saia` | tabela de raios (72 ângulos × 70 alturas, vales cheios) → cinta justa e franzida de z 1,058 a 0,925 → casco do perfil até a barra + `AMP·f·(1+dobra)` | 14 pregas; 68 mm da crista ao vale na barra; barra 0,738 m; cinta 0,325 m; barra a z 0,043 (frente) e 0,031 (costas); 2 cortes atrás, no fundo de pregas |
| escapulário | painel esticado (casco na horizontal) sobre túnica, saia, corda e couro, + dobras compridas e franzido na cinta | frente 270 mm, 245 sob o cinto; costas 225 mm; 3 e 2,5 dobras; barra a z 0,439 e 0,229 |
| `manga_esquerda` | tubo em volta do braço dobrado, 4 dobras saindo de dentro do cotovelo, boca que pende; nasce a 100 mm da junta do ombro, sob a mozeta, com debrum na raiz | boca a z 0,874 na guarda; 1 corte de 9 cm |
| `capuz` + `mozeta` | receita `criarCapuz`: alcance (casco) da cabeça + volume, superelipse, aba, fecho sob o queixo, descida pelo casco convexo **até a barra da mozeta** | um pano só, 161 vértices fundidos na costura; 10 pregas radiais que nascem abaixo do ombro; 0,574 m de largura na guarda; ápice z 1,776; **mozeta curta**: barra a z 1,27 na frente e dos lados e 1,25 atrás (antes 1,22 / 1,21 / 1,15) |
| nuca do capuz | fecha redonda, sem cauda: bojo de 3 cm (o peso do pano), 4 pregas em diagonal que descem de uma têmpora e morrem do outro lado (`CAPELO["NUCA"]`), 6 que caem e se abrem nos ombros (`QUEDA`) e um rolo macio na base do pescoço (`GOLA`) | pregas de 6 a 19 mm; passagem capuz-ombro alisada |

**Pose de costura.** Manga, capuz e mozeta são desenhados com os braços da guarda
(`POSE_COSTURA`) e voltam ao descanso pela inversa do skinning, com os pesos gravados no
`.npz`. Por isso no idle o caimento é o desenhado. Em T-pose as abas da mozeta sobem com o
braço.

**Pesos.** Saia: cós na pele do cinto; daí para baixo Hips + `sec_barra`, com a coxa a no
máximo 28% (`PESOS_SAIA`, também alvo das molas). Mozeta: Head → Neck → Spine2 por altura,
Shoulder no alto do ombro, Arm subindo ao longo do braço até 92%.

**Atributos** (vértice): `pano_prega` (0 = fundo do vale, 1 = crista ou sem prega; em toda a
malha `roupa`), `pano_st`, `pano_m`, `pano_borda`, `pano_barra`; face: `pano_folha`. O
capuz e a mozeta não têm `pano_perim` (o UV já vem pronto por canto). Espessura de 3 a
3,5 mm, debrum e sulco de pesponto como antes. A quina viva fica só na beirada.

**Remendos em memória no `modelo.py`** (para o dono de cada setor absorver):
- `ANIM.PESOS_SAIA` recebe o `SP.PESOS_SAIA`;
- `ANIM.pesar` é embrulhado para os `sec_capa` não tirarem peso do braço das abas da mozeta;
- `MAT.TEXTURAS["habito__barra"]` vira a lã do hábito enquanto ainda tiver lama.

### Conferência (pontos da peça de baixo por fora da de cima)
| Pose | mozeta e capuz | saia | escapulário |
|---|---|---|---|
| idle-loop (quadros 1 e 49) | 0 | 0 | 0 à vista; ~48 pontos da túnica a z 1,41, escondidos sob a mozeta |
| apresentação | 0 | 0 | idem (31) |
| T-pose | túnica: 2 pontos, 0,3 mm | 0 | 0 |

Perna fora da saia: **0 vértices** no parado, no andar, no correr e no giro, na medida do
Revisor no `.glb` (rodada 4). A medida do `modelo.py`, com tolerância zero
(`pano/medidas_animacao.json`), dá T-pose 0, idle-loop 0 em 97 quadros e, no pior quadro,
1 ponto a 0,6 mm no walk-loop e 3 pontos a 1,9 mm no run-loop, que não aparecem. **No
`rig_teste.png` (coxa a 75°) a perna fura a frente da saia e do escapulário, mais do que
antes**: é o preço de a saia não seguir mais a coxa.

## Malhas
| Malha | Triângulos | Peças do design dentro dela | Como deforma |
|---|---|---|---|
| `corpo` | 15 288 | corpo e olhos 13 758, veias 1 244, barba 286; zonas de necrose e tinta | pesos MakeHuman; barba e veias com `vestir` |
| `roupa` | 41 355 | habito_saia 6 932, capuz 5 861, capuz_forro 4 625, pes_panos 4 044, habito_tronco 3 866, mozeta 3 448, cinto_corda 3 043, manga_esquerda 2 844, escapulario_costas 2 298, meias 2 066, escapulario_frente 1 982, manga_direita 420, faixa_braco 812 (peças contadas antes de o cós novo tirar faces escondidas, por isso a soma passa do total) | casca/`vestir`; saia com `pesos_saia`; ver "Peças" |
| `cajado` | 14 309 | cajado_haste 13 353, campainha 956 | 100% `RightHand` |
| `armadura` | 11 949 | ombreiras 6 237, ombreira_correias 966, cinto_couro 2 109, cinto_argolas 1 192, bracadeira 1 445 | ver `armadura.py` |
| `acessorios` | 12 275 | escapulario_coluna 4 879, escapulario_franja 430, livro_capa 2 334, rosario 2 140, cranio_cinto 1 004, tinteiro_chifre 792, corrente 696 | props no osso; coluna e franja seguem o escapulário |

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
| faixa_braco | `roupa` (`cinza_mortalha`) | `remates.faixa_do_braco`: tira de linho de 27 mm em hélice, 2 voltas de 1 a 7,5 cm acima do cotovelo, com o raio medido na manga e na pele; cobre a divisa com a necrose; as pontas da tira entram sob o nó, e as 2 pontas soltas são fitas deitadas (vestir) | RightArm, RightForeArm |
| habito_saia | `roupa` (`habito` / `habito__avesso`) | pregas desenhadas (ver "Pano"); `SP.pesar_saia` | Hips, UpLegs, Legs (+ `sec_barra`) |
| cós da saia | `roupa` | `remates.assentar_cos`: tira o que passa de 3,5 cm acima do centro da corda e encosta a borda na túnica, 4 mm para dentro, a z 1,004: nenhuma borda aparece acima da corda | Hips |
| escapulario_frente / escapulario_costas | `roupa` (`tinta_preta`) | painel esticado com dobras, numa faixa só, separado no ombro; acima da corda/cintura pesos do corpo, abaixo os da saia | Spine*, Hips, pernas (+ `sec_barra` abaixo de 0,80) |
| escapulario_coluna / escapulario_franja | — | **só âncoras** para o Props (`pano/ancoras_props.json` e `ctx["ancoras_escapulario"]`): 14 vértebras + sacro no meio do painel de trás (a 1ª 12 mm abaixo da barra da mozeta, medida no pano), 5 falanges na barra da frente a cada 5,5 cm | — |
| cinto_corda | `roupa` | anel torcido por cima do escapulário na frente e por baixo dele nas costas; nó a −40°; ponta longa até z 0,62 com nó, curta (~22 cm) para −60°; vestir com os pesos da saia | Hips, pernas |
| mozeta | `roupa` (`cinza_mortalha__la` / `__avesso`) | mesmo pano do capuz (ver "Pano"); pesos do `.npz` | Spine2, Shoulders, Arms (+ `sec_capa`) |
| capuz | `roupa` (`cinza_mortalha__la`) | receita `criarCapuz` (ver "Pano"); pesos do `.npz` | Head, Neck, Spine2 |
| capuz_forro | `roupa` (`tinta_preta`) | folha de dentro do capuz | idem |
| manga_esquerda | `roupa` (`habito` / `habito__avesso`) | tubo desenhado no braço dobrado (ver "Pano"); pesos do `.npz` | LeftArm, LeftForeArm |
| props (cajado, livro, corrente, tinteiro, crânio, rosário) | `cajado`, `acessorios` | props.py; 100% no osso | RightHand, Hips, LeftHand |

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
- Nenhum pano é simulado: tudo é construção direta, com as pregas desenhadas.
- 2 cortes na saia (o design pede 3 a 5) e nenhum na mozeta: pano limpo.
- 14 pregas na saia (o design v3 fala em 12), pela densidade da capa da referência.
- A túnica recolhe até 32 mm no alto do ombro, sob a mozeta, e 4 mm sob a cinta: evita
  que ela apareça com o braço erguido.
- Túnica, meias e manga direita continuam cascas sem espessura.
- Sulcos sob as correias da ombreira não foram feitos: dependem da posição das correias.
- Faces que nenhuma câmera vê em 5 poses são apagadas (avesso da saia acima de 0,45 m etc.).

## Leve
`kits/glb_leve/` tem o corpo e as peças dos níveis 0 a 6 para o jogo: até 30 000 triângulos e 7 draws com qualquer kit, contra
95 000 a 105 000 da cheia. Mesmo esqueleto de 91 ossos, mesmas 10 ações, mesma troca de peça. Como gerar, orçamento e
arquivos: seção "Leve" de `kits/LEIA.md`.

O que muda em relação à cheia, só visível de muito perto:
- a trama do pano some (3,3 mm por texel no corpo; a cheia usa ladrilho de 0,6 a 1 mm); dobra, costura e barra ficam;
- conta do terço tem 16 triângulos; rebite e linha de página viram relevo pintado;
- veias da mão um pouco mais macias; penas de aço sem espessura.

## Segunda família (linha Do Claustro)
Números, geração e níveis: `kits/LEIA.md`, "Segunda família". Todas são uma malha com pesos no esqueleto de 91 ossos.

| Peça | Objeto | Técnica | Ossos |
|---|---|---|---|
| Vara de freixo | `arma_t1b` | modelada à mão, rígida; campainha pendurada | `RightHand`, `sec_campainha_1` |
| Coifa | `cabeca_t1b` | pano do capuz recortado e empurrado; nós e boca por cima | `Head` |
| Cilício | `peito_t1b` | pano da mozeta recortado; franja, coluna e disciplinas modeladas | `Spine*`, ombros e braços; coluna em `Hips` e `sec_barra_T1` |
| Mangas | `bracos_t1b` | tubo à volta do antebraço, atilho e alfinetes | `RightForeArm`, `LeftForeArm` |
| Barra | `pernas_t1b` | pano da saia recortado; 14 selos de chumbo | `sec_barra_*3` (a beira da saia) |
| Sandálias | `pes_t1b` | sola e correias | `*Foot`, `*ToeBase`, `*Leg` |
| Carta do bispo (sobre o Cilício ou o peito 0) | `carta` | folha presa por alfinete | `Spine2` |

Conferido nas 26 ações: a Vara não corta corpo nem peça nenhuma, exceto em `snuff` (0,53 s), em que a ponta encosta na lã da Barra. A
mozeta espreita por fora da gola 0,7% em média (pior: 3,2%, `shovel_smash` a 0,62 s). A leve e a cheia veem o mesmo a menos de
0,05% dos raios, fora a `death` (0,22%, forro da saia).

Simplificações: na leve, selo com 16 triângulos, nó com 8 e fio de franja com 3; a prova do salmo e os alfinetes são pintura e relevo.

### Foice (arma nova, ficheiros `arma_gadanha`)
| Peça | Objeto | Técnica | Ossos |
|---|---|---|---|
| Foice | `arma_gadanha_t1` | cabo torto da família, duas pegas, argola e corda; lâmina entre duas curvas (costas e fio), nervo e esporão em anéis fechados; rígida | `RightHand`, `sec_campainha_1` (o sino) |

Forma B, "de guerra", com o contorno de `conceitos/foice.py`. Números, ações em que vale e níveis: `kits/LEIA.md`, "Foice".
Simplificações: a cunha da argola saiu, porque o esporão nasce ali; rebites, carepa, sulco, trepadeira, escrita e rachas são pintados. Na leve, chapa e nervo são uma casca só,
e as seis voltas de corda são uma manga lisa com o relevo na textura. A lâmina leve é feita à mão, com 36 passos, em vez de reduzida.

### Varinha (arma nova, `arma_varinha_t1`)
| Peça | Objeto | Técnica | Ossos |
|---|---|---|---|
| Varinha | `arma_varinha_t1` | dois ossos em anéis ao longo de uma espiral, com o corte solto da torção para a malha não enrugar; conta e espigão de torno; pega de couro do cajado; rígida | `RightHand` |

Forma A, "Osso torcido", com a linha de `conceitos/varinha_grimorio.py`. Um visual só. Números, folgas e ponto do tiro: `kits/LEIA.md`, "Varinha".
Simplificações: poros, veios, fendas, o reflexo do ferro e a luz da conta nos ossos são pintados; o miolo da pega é aberto, porque o couro o tapa; na leve, a tira de couro é uma manga lisa.

### Grimório (arma nova, `arma_grimorio_t1`)
| Peça | Objeto | Técnica | Ossos |
|---|---|---|---|
| Grimório | `arma_grimorio_t1` | dois maços de folhas em perfil abaulado, tábuas, friso e cantoneiras chanfrados, lombada com nervos, fechos, corrente de elos e tira de couro à volta da mão; rígido | `LeftHand` |

Forma B, "Livro proibido", com as medidas de `conceitos/varinha_grimorio.py`. Um visual só. Números, pose de que precisa, folgas e ponto da luz: `kits/LEIA.md`, "Grimório".
Simplificações: gravura, texto, folhas do corte, ferrugem e o reflexo do ferro são pintados; a corrente não balança; a tira tem 28 mm em vez dos 40 do desenho, para caber entre o
polegar e os dedos; o polegar fica ao longo da tábua, porque não chega à dobra; três contas do terço entram no couro da lombada, do lado que não se vê; na leve, os cravos são pintados.

### Matraca (arma nova, pega curta)
| Peça | Objeto | Técnica | Ossos |
|---|---|---|---|
| Matraca | `arma_matraca_t1` | duas tábuas fechadas com covas e botões, dobradiça de três elos, pega de couro da família; rígida, em dois pedaços | `RightHand`; a tábua de trás, os botões e o elo do meio em `sec_matraca_1` |

**Osso novo:** `sec_matraca_1`, filho de `RightHand`, só nos dois `corpo.glb` dos kits (92 ossos). Entrou no fim da lista; nada do que lá estava mudou.
O `venancio-cardo.glb` e o `.fbx` não o têm. Números, folgas, níveis e notas para quem anima: `kits/LEIA.md`, "Matraca".
Simplificações: cravos só na cheia (na leve são pintados); rebites, cera, racha e corda cosida são só cor.

### Acertos de `acerto_b.py` (cheia e leve)
Só mudam o lugar e os pesos dos pontos (no `corpo.glb`, também cerca de 110 faces na cheia e 16 na leve, que só se viam a furar, encolhem para um ponto). UV, normais, imagens, ossos e ações
ficam iguais; a folha de fora da mozeta e a saia não se mexem, por isso todas as peças assentam como antes.

| O quê (área vista a 52 graus, no pior lado) | Cheia, antes e depois | Leve, antes e depois |
|---|---|---|
| Barra, `death` 1,2 a 2,4 s: saia por cima da faixa | 15 e 3 cm² | 63 e 5 cm² |
| Barra, `death` 2,47 e 2,53 s | 33 e 7 cm² | 69 e 27 cm² |
| Sandálias, `death` 1,2 a 2,3 s: sola pelo pano | 14 e 0 cm² | 11 e 0 cm² |
| Mozeta furada, soma das poses de todas as ações | 1983 e 631 cm² | 1733 e 908 cm² |
| Cilício, ombro direito, `attack_3` e `attack_2`: faixa clara pela pele (visto de 30 a 55 graus, a câmera do jogo é a 42) | 36 e 4 cm² | 38 e 7 cm² |
| Cilício, o mesmo em `shovel_smash`, `pit`, `order` | 36 e 6 cm² | 33 e 6 cm² |

O que resta:
- **Barra leve, 2,47 s** (um quadro): junto do chão, do lado do livro, a própria saia vira do avesso e o forro cruza-se com ela.
- **Barra, 2,47 a 2,53 s** (três quadros), do lado da Vara: a saia vira de um quadro para o outro e o forro escuro tapa um pedaço da faixa: 135 cm² na cheia e 153 na leve no quadro 75 (eram 171 e 187), 26 e 61 no 77. A 52° passa por dobra do pano.
- **Barra leve, deitado (2,6 s em diante):** a beira de baixo, encostada ao chão, mostra até uns 37 cm² de saia, como antes do acerto.
- **Mozeta em `attack_3`, 0,0 s:** a fenda em arco junto da bainha é a orla dela própria dobrada; só sai refazendo o pano.
- **Mozeta em `death`, versão cheia:** lasca pequena no ombro direito.
- **Cilício:** ficam fios de até 7 cm² (uns 6 pixels a 1280 × 720) nas costas do ombro nesses golpes, e até uns 6 cm² no ombro esquerdo em `shovel_smash`, que já lá estavam.
  A beira da pele no ombro direito tem agora um recorte um pouco diferente. Onde quase não furava, abriu um pouco: `scythe_spin` até 3 cm² (era 1) e, só na cheia, `ult_tenebrae` 5,5 e `attack_1` 3 (eram menos de 1). Caído, no fim da `death`, a faixa clara
  aparece mais por baixo da beira na leve (10 cm², era 1), só de costas e com a câmera baixa.

## Instruções de uso
O personagem sai em **5 malhas skinned** (`corpo`, `roupa`, `cajado`,
`acessorios`, `armadura`) com um esqueleto só.
- **Godot 4:** importe o `.glb`. Em *Import → Skeleton3D → Retarget*, use
  `BoneMap` com `SkeletonProfileHumanoid` (reconhece os nomes `mixamorig:*`). Os
  `sec_` ficam fora do perfil e continuam animando o pano; as 10 ações vêm no `.glb`.
- **Unity:** importe o `venancio-cardo.fbx`; em *Rig*, *Animation Type = Humanoid*,
  *Avatar Definition = Create From This Model*. Ative *Emission* em `olhos` e
  `espectral`.
- **Mixamo:** envie o **`venancio-cardo_mixamo.fbx`** (só os 52 ossos Mixamo, com os
  pesos de antes dos `sec_`). O `venancio-cardo.fbx` tem os 91 ossos e o Mixamo
  não aceita os extras. Baixe as animações em FBX.
- **Web (three.js):** `GLTFLoader` + `AnimationMixer` (`SkinnedMesh`, 4 influências):
  ```js
  new GLTFLoader().load('venancio-cardo.glb', (g) => scene.add(g.scene));
  ```
  As partes emissivas usam `emissive`/`emissiveIntensity`; um `UnrealBloomPass`
  realça olhos, veias e runas. `g.scene.getObjectByName('cajado')` acha o cajado.
