# Venâncio Cardo: modelo 3D

Humano realista riggado: corpo MakeHuman (malha única) com esqueleto Mixamo de
52 ossos em T-pose, roupas em casca/vestir e acessórios presos aos ossos.
Gerado por `python3 personagens/venancio-cardo/modelo.py` (≈25 s, Cycles CPU).

Arquivos: `venancio-cardo.glb` (web, Godot), `venancio-cardo.fbx` (Mixamo, Unity),
`tpose.png`, `preview.png`, `silhueta.png` e `rig_teste.png`.

Versão atual: redesign "necromante". O render entregue é o **#9** da sequência
(`.iteracoes/009.png`, 2026-12-21). O #8 foi regerado pelo Diretor depois da correção
das cores. O #9 traz os ajustes da rodada 3 do Revisor: panos dos pés, crânio do cinto,
tinteiro e livro com as medidas ratificadas (ver "Rodada 3" abaixo).

## Inspeção (`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`)
| Item | Valor |
|---|---|
| problemas | `[]` |
| altura do corpo (T-pose) | 1,72 m (alvo 1,72 m) |
| caixa total (com cajado e almas, T-pose) | 1,72 × 2,02 m (largura × prof.) |
| triângulos | 88 854 (limite 100 000; eram 85 082 no #8, +3 772 dos panos dos pés) |
| malhas | 44 (45 peças: os `olhos` são parte do `corpo`) |
| ossos | 52 (os 22 essenciais Mixamo presentes) |
| influências por vértice | máx. 4 |
| vértices sem peso | 0 |
| tamanho do .glb | ~2,9 MB (`.fbx` ~4,7 MB) |
| materiais | os 10 da paleta, nenhum extra |

Na pose de apresentação o topo do crânio do abade fica em 2,01 m.

## Peças
| Peça (design) | Objeto | Técnica | Osso(s) |
|---|---|---|---|
| corpo | `corpo` | criar_humano | todos (pesos MakeHuman) |
| olhos | `corpo` (material `olhos`) | criar_humano | Head |
| barba | `barba` | casca 2 mm, sem ocultar | Head |
| meias | `meias` | casca 5 mm, ocultar | coxas e canelas |
| pes_panos | `pes_panos` | "bota de pano" + 12 tiras enroladas, **vestir** com os pesos do corpo, ocultar o peito do pé (ver Rodada 3) | Foot, ToeBase, Leg |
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
| cranio_cinto | `cranio_cinto` (+ cordão vertical) | prender (pendurado na lateral do quadril direito) | Hips |
| rosario | `rosario` | prender (fio modelado na pose) | LeftHand |
| mao_direita_necrose | `mao_direita_necrose` | casca 1 mm, ocultar | RightForeArm, RightHand, falanges 1–2 |
| mao_direita_pontas | `mao_direita_pontas` | casca, ocultar | falanges 3 da direita |
| veias_antebraco | `veias_antebraco` | prender (3 veias + 3 ramos, projetadas na casca) | RightForeArm |
| veias_mao | `veias_mao` | prender (3 veias no dorso) | RightHand |
| mao_esquerda_manchas | `mao_esquerda_manchas` | casca, ocultar | falanges 3 de polegar, indicador e médio |
| livro_capa / miolo / cantoneiras / runa / luz_folhas / fita | mesmos nomes | prender | Hips |
| corrente | `corrente` (11 elos + elo partido) | prender | Hips |
| tinteiro_chifre (+ aro de ferro e tira) | `tinteiro_chifre` | prender (frente-direita do cinto) | Hips |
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
1. **Livro:** ficou menor, hoje 0,20 × 0,28 × 0,09 m (largura × altura × espessura,
   medidas ratificadas no `design.json`). A capa está girada 72° para fora e o livro
   encosta na lateral da coxa esquerda, a 7 mm da saia.
2. **Olhos:** os globos ficaram 12% maiores e 1,5 mm mais à frente, e a emissão subiu
   de 6 para 16. Hoje o `modelo.py` lê o 16 de `materiais.olhos.emissao` no `design.json`. Agora são o ponto mais aceso do rosto e jogam luz
   verde-azulada nas pálpebras. Na vista 3/4 do preview só o olho direito aparece,
   porque a parede do capuz esconde o esquerdo. De frente (az 0–10°) aparecem os dois.
3. **Mão direita:** fecha na haste (conferido em close nas vistas de -30° e 30°).

## Rodada 3 (Revisor, render #9)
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
- `habito_tronco` e `meias` são cascas sem espessura (Solidify) para economizar
  ~10 mil triângulos. A bota de `pes_panos` também é uma superfície sem espessura.
  Só as tiras por cima dela têm espessura real (5,5 mm). O material não tem backface culling, então não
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

## Dúvidas para o Diretor e o Designer
As três dúvidas anteriores (livro, olhos 16 e pose) foram ratificadas pelo Designer
no `design.json` e estão resolvidas. Ficam estas:
1. **Crânio do cinto:** o design pede o centro em ~(-0,22, -0,03, 0,84). Ali o
   crânio (~11,7 cm de altura, ~11 cm de fundo, com a face para fora) entraria
   ~5 cm no quadril, porque nessa altura a saia tem ~0,21–0,22 m de meia-largura.
   Ele foi afastado na horizontal até ficar a 6–9 mm da saia, com centro em
   (-0,299, -0,028, 0,84). Vale corrigir a coordenada no design, ou o Artista de
   props pode fazer um crânio menor ou virado de lado para ele ficar mais rente.
2. **Tinteiro:** a boca pedida em ~(-0,16, -0,12, 0,96) fica dentro da saia ou da
   ponta direita da estola. Ela foi empurrada para fora até ter 6 mm de folga e
   ficou em (-0,195, -0,138, 0,962). Visto de lado (câmera a -90°), a pena parece
   cruzar o antebraço direito, mas a distância real na pose é de 7 cm.
3. **Livro:** o centro sugerido, ~(+0,23, -0,01, 0,78), também fica dentro da
   saia. A regra de "7 mm da saia" leva o centro a (0,313, -0,037, 0,78), o mesmo
   lugar dos renders #6 a #8.
4. **`pes_panos`:** o design diz `tecnica: "casca"`. Hoje a peça sai da pele do
   corpo (como uma casca), mas é remalhada e riggada com `vestir`. Vale trocar para
   `vestir` no `design.json`.
5. **Guia AAA (`estudio/guias/personagem-realista.md`):** esta rodada não
   refatorou o modelo. Pelo guia, ainda estão fora do alvo:
   - **Triângulos:** 88 854, acima dos 40–70 mil sugeridos para PC/console.
   - **Malhas:** 44, contra ≤ 10 sugeridas. Dá para juntar as peças rígidas de
     mesmo material e osso: livro, tinteiro, cajado e almas.
   - **Ossos secundários:** o livro, a corrente, o crânio do cinto e o tinteiro
     ainda não têm ossos secundários para spring bones (isso é do setor
     Animador).
   - **Córnea e LODs:** não há córnea brilhante separada (os olhos são
     emissivos) nem LODs.

   Se o Diretor quiser esse padrão, é uma rodada própria de otimização.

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
