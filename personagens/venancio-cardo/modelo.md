# Venâncio Cardo: modelo 3D

Humano realista riggado: corpo MakeHuman (malha única) com esqueleto Mixamo de
52 ossos em T-pose, roupas em casca/vestir e acessórios presos aos ossos.
Gerado por `python3 personagens/venancio-cardo/modelo.py` (≈25 s, Cycles CPU).

Arquivos: `venancio-cardo.glb` (web, Godot), `venancio-cardo.fbx` (Mixamo, Unity),
`tpose.png`, `preview.png`, `silhueta.png` e `rig_teste.png`.

Versão atual: redesign "necromante" (renders #6 e #7 da sequência; o #7 é o entregue).

## Inspeção (`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`)
| Item | Valor |
|---|---|
| problemas | `[]` |
| altura do corpo (T-pose) | 1,72 m (alvo 1,72 m) |
| caixa total (com cajado e almas, T-pose) | 1,72 × 2,02 m (largura × prof.) |
| triângulos | 85 082 (limite 100 000) |
| malhas | 44 (45 peças: os `olhos` são parte do `corpo`) |
| ossos | 52 (os 22 essenciais Mixamo presentes) |
| influências por vértice | máx. 4 |
| vértices sem peso | 0 |
| tamanho do .glb | ~2,8 MB |
| materiais | os 10 da paleta, nenhum extra |

Na pose de apresentação o topo do crânio do abade fica em 2,01 m.

## Peças
| Peça (design) | Objeto | Técnica | Osso(s) |
|---|---|---|---|
| corpo | `corpo` | criar_humano | todos (pesos MakeHuman) |
| olhos | `corpo` (material `olhos`) | criar_humano | Head |
| barba | `barba` | casca 2 mm, sem ocultar | Head |
| meias | `meias` | casca 5 mm, ocultar | coxas e canelas |
| pes_panos | `pes_panos` | casca 6 mm com faixas em espiral (2,5 mm), ocultar o peito do pé | Foot, ToeBase, Leg |
| habito_tronco | `habito_tronco` | casca 15 mm alisada; braço direito só até o cotovelo | tronco, clavículas, braços |
| manga_esquerda | `manga_esquerda` | vestir (cone + 7 farrapos de 5–14 cm); Hand → ForeArm | LeftForeArm |
| manga_direita | `manga_direita` | vestir (curta, 6 farrapos sobre o cotovelo); ForeArm/Hand → Arm | RightArm |
| habito_saia | `habito_saia` | vestir + `pesos_saia` (16 tiras, 3 rasgos) | Hips, UpLegs, Legs |
| capuz | `capuz` | vestir; Arm → Shoulder; pesos suavizados | Head, Neck, Spine2, clavículas |
| capuz_forro | `capuz_forro` | vestir (4 mm para dentro) | idem |
| mozeta | `mozeta` | vestir (casca afastada em sino + 15 pontas); Arm ≤ 20% | Spine2, clavículas, braços |
| estola | `estola` | vestir (fita sobre capuz/mozeta até o cinto) | Spine*, Neck, clavículas |
| estola_pontas | `estola_pontas` | vestir com os pesos da SAIA | Hips, UpLegs, Legs |
| estola_ossos | `estola_ossos` | vestir com os pesos da estola (vértebras + pares de falanges, vértebra grande na nuca) | idem estola |
| estola_ossos_pontas | `estola_ossos_pontas` | vestir com os pesos de estola_pontas (+ falange pendurada) | idem saia |
| cinto_corda | `cinto_corda` | vestir com os pesos da saia (ver simplificações) | anel 100% Hips; pontas seguem a coxa |
| cranio_cinto | `cranio_cinto` (+ cordão) | prender | Hips |
| rosario | `rosario` | prender (fio modelado na pose) | LeftHand |
| mao_direita_necrose | `mao_direita_necrose` | casca 1 mm, ocultar | RightForeArm, RightHand, falanges 1–2 |
| mao_direita_pontas | `mao_direita_pontas` | casca, ocultar | falanges 3 da direita |
| veias_antebraco | `veias_antebraco` | prender (3 veias + 3 ramos, projetadas na casca) | RightForeArm |
| veias_mao | `veias_mao` | prender (3 veias no dorso) | RightHand |
| mao_esquerda_manchas | `mao_esquerda_manchas` | casca, ocultar | falanges 3 de polegar, indicador e médio |
| livro_capa / miolo / cantoneiras / runa / luz_folhas / fita | mesmos nomes | prender | Hips |
| corrente | `corrente` (11 elos + elo partido) | prender | Hips |
| tinteiro_chifre (+ aro de ferro e tira) | `tinteiro_chifre` | prender | Hips |
| tinteiro_luz | `tinteiro_luz` | prender | Hips |
| pena | `pena` | prender | Hips |
| cajado_haste / cajado_ponteira | mesmos nomes | prender (modelado na pose) | RightHand |
| cajado_amarras | `cajado_amarras` (5 voltas + 2 tiras pelas têmporas) | prender | RightHand |
| cranio_abade (+ mandíbula) | `cranio_abade` | prender (voxel remesh + booleano das órbitas) | RightHand |
| cranio_abade_orbitas | `cranio_abade_orbitas` | prender | RightHand |
| campainha | `campainha` (3 elos, argola, sino, badalo) | prender | RightHand |
| alma_chamada | `alma_chamada` | prender (modelada na pose, 20 cm sob a palma) | LeftHand |
| alma_chao / alma_baixa | mesmos nomes | prender | Hips |
| alma_ombro | `alma_ombro` | prender (modelada na pose) | Spine2 |
| alma_cranio | `alma_cranio` | prender (modelada na pose) | Head |

## Pose de apresentação (corrigida no `design.json`, ver `pose_notas`)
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

## Pedidos do Diretor (render #6)
1. **Livro:** ficou 27% menor (0,204 × 0,088 × 0,277 m). A capa está girada 72° para
   fora e o livro encosta na lateral da coxa esquerda, a 7 mm da saia.
2. **Olhos:** os globos ficaram 12% maiores e 1,5 mm mais à frente, e a emissão subiu
   de 6 para 16 (no `modelo.py`). Agora são o ponto mais aceso do rosto e jogam luz
   verde-azulada nas pálpebras. Na vista 3/4 do preview só o olho direito aparece,
   porque a parede do capuz esconde o esquerdo. De frente (az 0–10°) aparecem os dois.
3. **Mão direita:** fecha na haste (conferido em close nas vistas de -30° e 30°).

## Simplificações
- `pes_panos`, `habito_tronco` e `meias` são cascas sem espessura (Solidify) para
  economizar ~10 mil triângulos. O material não tem backface culling, então não
  aparecem buracos.
- `cinto_corda` usa **vestir com os pesos da saia**, não `prender` em Hips. O anel
  na cintura sai 100% Hips, igual ao prender, mas as pontas penduradas seguem a coxa
  e não atravessam a saia no passo.
- O aro e a tira do tinteiro estão na mesma malha do chifre (2 materiais). O cordão
  do crânio pequeno está na malha do crânio (material `cinza_mortalha`).
- Não há arame no crânio do abade (opcional no design). A mandíbula está na mesma
  malha do crânio, 8 mm abaixo (boca entreaberta).
- A mozeta não tem rasgos verticais separados: 3 das 15 pontas são longas e finas.
- O capuz tem pesos suavizados. Com giros de cabeça muito grandes (>30°), a borda
  pode encostar na mozeta.
- O livro é rígido em Hips. Com a coxa esquerda muito levantada (75° no
  rig_teste), a saia passa por trás dele.

## Dúvidas para o Designer
1. **Livro:** o design pedia `-30°` em Z para a capa "olhar para frente-esquerda",
   mas na convenção (+X = esquerda) quem faz isso é `+Z`. Depois do pedido do Diretor
   o livro ficou com +72° e 73% do tamanho. Vale atualizar as medidas no
   `design.json`?
2. **Olhos:** a emissão de `olhos` no `design.json` continua 6, mas o modelo usa 16 (pedido
   do Diretor). Querem levar o 16 para o design?
3. **Pose:** `pose_apresentacao` mudou em Head, LeftArm, RightArm, RightForeArm e
   RightHand (motivos acima e em `pose_notas`). O `design.json` foi regravado com o
   mesmo conteúdo e indentação expandida.

## Instruções de uso
- **Godot 4:** importe o `.glb`. Em *Import → Skeleton3D → Retarget*, use
  `BoneMap` com `SkeletonProfileHumanoid`. O perfil reconhece os nomes Mixamo
  (`mixamorig:*`), e animações Mixamo/humanoides podem ser reaproveitadas.
- **Unity:** importe o `.fbx` e, em *Rig*, escolha *Animation Type = Humanoid* e
  *Avatar Definition = Create From This Model*. O mapeamento dos ossos Mixamo é
  automático. Os materiais vêm com as cores da paleta. Para a luz dos olhos, do
  crânio e das almas, ative *Emission* nos materiais `olhos` e `espectral`.
- **Mixamo:** envie o `venancio-cardo.fbx`. O esqueleto já tem nomes Mixamo e
  pesos, então o Mixamo usa o rig existente e pula o auto-rig. Baixe as animações
  "Without Skin" ou "With Skin" em FBX.
- **Web (three.js):** carregue com `GLTFLoader` e anime com `AnimationMixer`
  (`SkinnedMesh`, 4 influências por vértice):
  ```js
  new GLTFLoader().load('venancio-cardo.glb', (g) => scene.add(g.scene));
  ```
  As partes emissivas usam `emissive` e `emissiveIntensity` do glTF. Um
  `UnrealBloomPass` deixa os olhos e as almas com brilho.
