# Venâncio Cardo: modelo 3D

Humano realista riggado: corpo MakeHuman com esqueleto Mixamo de 52 ossos em
T-pose, roupas feitas com casca/vestir e props rígidos pesados 100% no osso de
cada um. Para gerar, rode `python3 personagens/venancio-cardo/modelo.py`
(≈45 s, Cycles CPU).

Arquivos: `venancio-cardo.glb` (web, Godot), `venancio-cardo.fbx` (Mixamo, Unity),
`tpose.png`, `preview.png`, `silhueta.png` e `rig_teste.png`.

Versão atual: **rodada de otimização para padrão de jogo**, render **#12**
(`.iteracoes/012.png`, 2026-12-21). Ela vem antes das texturas: a partir daqui, a
topologia e as malhas são definitivas para o Artista de materiais e o Animador. O
render anterior de referência é o #11 (85 494 triângulos, 33 malhas).

## Inspeção (`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`)
| Item | #11 (antes) | **#12 (agora)** |
|---|---|---|
| problemas | `[]` | **`[]`** |
| altura do corpo (T-pose) | 1,72 m | **1,72 m** (alvo 1,72 m) |
| caixa total (com cajado e almas, T-pose) | 1,72 × 2,02 m | 1,718 × 2,015 m (largura × prof.) |
| triângulos | 85 494 | **64 142** (−21 352, −25%; guia: 40–70 mil) |
| malhas | 33 | **5** (guia: ≤ 10) |
| ossos | 52 | 52 (os 22 essenciais Mixamo presentes) |
| influências por vértice | máx. 4 | máx. 4, somas normalizadas em 1,000 (conferido no `.glb`) |
| vértices sem peso | 0 | 0 |
| `.glb` / `.fbx` | 3,2 MB / 4,2 MB | **2,6 MB / 2,3 MB** |
| materiais | — | 19: as 10 cores da paleta e 9 variantes `<cor>__<superficie>` do design, nenhuma cor nova |

Na pose de apresentação, o topo do crânio do abade fica em 2,01 m.

## Malhas (rodada de otimização)
As peças que deformam com o mesmo esqueleto ficam numa malha só, com **um
material por face**. Os nomes de material são os da paleta e das variantes do
`design.json`.

| Malha | Triângulos | Materiais (slots) | Peças do design dentro dela | Como deforma |
|---|---|---|---|---|
| `corpo` | 15 830 | `pele`, `olhos`, `necrose`, `tinta_preta__pele`, `cinza_mortalha__pelo`, `espectral` | corpo (14 300, com os olhos e as zonas de material da mão), barba (286), veias_antebraco (932), veias_mao (312) | pesos do MakeHuman; barba e veias com os pesos do corpo (`vestir`) |
| `roupa` | 34 592 | `habito`, `cinza_mortalha`, `cinza_mortalha__la`, `tinta_preta`, `osso`, `cinza_mortalha__corda` | habito_saia (6 144), capuz + forro (4 830), habito_tronco (4 154), cinto_corda (4 108), pes_panos (4 044), mozeta (3 832), estola_ossos (2 144), meias (1 960), estola_ossos_pontas (1 096), manga_esquerda (756), manga_direita (616), estola (500), estola_pontas (408) | casca/`vestir` sobre o corpo; saia com `pesos_saia`; cinto e pontas da estola com os pesos da saia; ossos da estola com os pesos da estola |
| `cajado` | 5 130 | `tinta_preta__madeira`, `ferro`, `osso`, `espectral`, `tinta_preta__couro` | cajado_haste (haste, ponteira, amarras, crânio do abade e órbitas: 4 266), campainha (864) | rígido: 100% `RightHand` |
| `acessorios` | 7 148 | `tinta_preta__couro`, `osso__pergaminho`, `ferro`, `espectral`, `vermelho_rubrica`, `tinta_preta__chifre`, `osso__pena`, `osso`, `cinza_mortalha__corda` | livro_capa (livro inteiro: 2 334), rosario (2 088), cranio_cinto (1 078), corrente (856, 11 elos), tinteiro_chifre (com luz e pena: 792) | rígido: livro, corrente, tinteiro e crânio 100% `Hips`; rosário 100% `LeftHand` |
| `almas` | 1 442 | `espectral` | alma_chamada (`LeftHand`), alma_ombro (`Spine2`), alma_cranio (`Head`), alma_chao e alma_baixa (`Hips`), 250–298 cada | rígido: 100% no osso de cada alma |

**Por que esses grupos:**
- **`corpo` separado** por causa das shape keys futuras (expressões, piscar). A
  barba e as veias vão junto porque estão coladas na pele e precisam acompanhar
  as mesmas shape keys.
- **`roupa`**: todo o tecido, a corda e os ossos costurados na estola, porque
  deformam junto com o corpo. Fica uma malha só, com 6 materiais.
- **`cajado`**: é a "arma". Fica numa malha própria para a engine poder trocá-lo,
  escondê-lo ou largá-lo no chão (prop de cena) sem mexer no resto.
- **`acessorios`**: os rígidos do cinto e o rosário, todos sem física própria
  por enquanto.
- **`almas`**: são todas emissivas, com 1 material e 1 draw call. A engine pode
  desligá-las como efeito (LOD, menu de opções).

**Como achar uma peça dentro da malha** (para o Animador pesar os `sec_*` e para
o Artista de materiais):
- cada malha tem o atributo de vértice **`peca`** (INT, domínio POINT);
- o mapa id → nome da peça está em `ob["pecas"]` (JSON);
- nenhum vértice é fundido entre peças, então os elos da corrente, o livro e
  os elos, o sino e o badalo da campainha continuam ilhas separadas (use
  *loose parts* para separar os elos).

```python
import json
ob = bpy.data.objects["roupa"]
ids = {nome: int(i) for i, nome in json.loads(ob["pecas"]).items()}
at = ob.data.attributes["peca"].data
saia = [v.index for v in ob.data.vertices if at[v.index].value == ids["habito_saia"]]
```

O atributo e a propriedade existem só no Blender, durante o `modelo.py`. Não vão
para o `.glb` nem para o `.fbx`. Por isso o `animacao.py`, chamado pelo
`modelo.py` antes da exportação, consegue usá-los.

**UV (para o Artista de materiais):**
- `corpo`: o UV do MakeHuman. A barba usa o mesmo UV, e as veias ficam com UV
  (0, 0), porque são emissivas e sem textura.
- `roupa`: as cascas (habito_tronco, meias, mozeta) trazem o UV do MakeHuman. A
  saia, o capuz, as mangas, a estola, os ossos, os panos dos pés e o cinto ficam
  com UV (0, 0). A roupa inteira vai receber o `uv_mundo` em metros.
- `cajado`, `acessorios` e `almas`: o UV em metros do `props.py`, agora
  **reempacotado por malha** (sem ilhas sobrepostas dentro de 0–1) e com **a
  mesma densidade nas três**: **604 px/m numa textura de 1024 px** (0,590
  unidade de UV por metro). Antes era 1 062 px/m, mas cada prop ocupava um
  quadrado 0–1 próprio, e juntos eles se sobreporiam. Os `.glb` avulsos de
  `props/` mantêm o UV original.

## Peças
| Peça (design) | Malha | Técnica | Osso(s) |
|---|---|---|---|
| corpo | `corpo` | criar_humano | todos (pesos MakeHuman) |
| olhos | `corpo` (material `olhos`) | criar_humano | Head |
| barba | `corpo` (`cinza_mortalha__pelo`) | casca 2 mm, sem ocultar | Head |
| mao_direita_necrose | `corpo` (material `necrose`) | **zona de material** na pele (antes, casca de 1 mm) | RightForeArm, RightHand, dedos |
| mao_direita_pontas | `corpo` (`tinta_preta__pele`) | zona de material (falanges 3 da direita) | dedos da direita |
| mao_esquerda_manchas | `corpo` (`tinta_preta__pele`) | zona de material (falanges 3 de polegar, indicador e médio) | dedos da esquerda |
| veias_antebraco / veias_mao | `corpo` (`espectral`) | tubos projetados na pele; **vestir** (antes, prender) | RightForeArm, RightHand |
| meias | `roupa` | casca 5 mm, ocultar | coxas e canelas |
| pes_panos | `roupa` | "bota de pano" (Decimate 0,45) + 12 tiras enroladas; vestir | Foot, ToeBase, Leg |
| habito_tronco | `roupa` | casca 15 mm alisada | tronco, clavículas, braços |
| manga_esquerda / manga_direita | `roupa` | vestir (cone + farrapos) | LeftForeArm / RightArm |
| habito_saia | `roupa` | vestir + `pesos_saia` (96 colunas × 16 anéis, 16 dentes, 3 rasgos) | Hips, UpLegs, Legs |
| capuz + capuz_forro | `roupa` (`habito` por fora, `tinta_preta` por dentro) | vestir; **uma casca de 20 mm** com o forro na face de dentro | Head, Neck, Spine2, clavículas |
| mozeta | `roupa` (`cinza_mortalha__la`) | casca afastada em sino (Decimate 0,5) + 15 pontas; vestir; Arm ≤ 20% | Spine2, clavículas, braços |
| estola / estola_pontas | `roupa` (`tinta_preta`) | vestir (pontas com os pesos da saia) | tronco / Hips, pernas |
| estola_ossos / estola_ossos_pontas | `roupa` (`osso`) | vestir com os pesos da estola / das pontas | idem |
| cinto_corda | `roupa` (`cinza_mortalha__corda`) | vestir com os pesos da saia | anel 100% Hips; pontas seguem a coxa |
| cajado_haste, cajado_ponteira, cajado_amarras, cranio_abade, cranio_abade_orbitas | `cajado` | props.py; 100% no osso | RightHand |
| campainha | `cajado` | props.py; 100% no osso (ilhas separadas para a cadeia `sec_`) | RightHand |
| livro_capa, livro_miolo, livro_cantoneiras, livro_runa, livro_luz_folhas, livro_fita | `acessorios` | props.py; 100% no osso | Hips |
| corrente | `acessorios` (11 elos + elo partido, ilhas separadas) | props.py; 100% no osso | Hips |
| tinteiro_chifre, tinteiro_luz, pena | `acessorios` | props.py; 100% no osso | Hips |
| cranio_cinto | `acessorios` | props.py; 100% no osso | Hips |
| rosario | `acessorios` | props.py; 100% no osso | LeftHand |
| alma_chamada, alma_ombro, alma_cranio, alma_chao, alma_baixa | `almas` | props.py; 100% no osso | LeftHand, Spine2, Head, Hips, Hips |

## Otimização: o que mudou (render #11 → #12)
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

## Pega do cajado (rodada de otimização)
O `modelo.py` lê as falanges de `pose_apresentacao` e soma os ajustes de
`AJUSTE_PEGA`, que têm no máximo ±5° por falange (o código recusa ajuste maior).

**Valores finais em Z, falanges 1/2/3:**

| Dedo | Design | Ajuste | **Final** |
|---|---|---|---|
| indicador | 35/45/30 | −5/−5/0 | **30/40/30** |
| médio | 37/47/30 | −5/−5/−5 | **32/42/25** |
| anelar | 39/49/30 | −5/−5/−5 | **34/44/25** |
| mínimo | 40/50/30 | −5/−5/−5 | **35/45/25** |
| polegar | (não está no design) | — | 0/0/0 |

**Folga mínima entre a pele e a madeira da haste** (mm; negativo = dentro),
medida vértice a vértice na pose de apresentação:

| Região | Design puro (#11, com as cascas) | **Final (#12)** |
|---|---|---|
| indicador 1/2/3 | −4,2 / −3,6 / −3,0 | **+1,4 / +1,2 / +1,5** ✔ |
| anelar 1/2/3 | −5,7 / −5,0 / −3,0 | **+0,2 / +0,2 / +1,3** ✔ |
| médio 1/2/3 | −5,1 / +1,7 / +4,6 | −0,4 (2 vértices na junta) / +7,1 / +10,5 |
| mínimo 1/2/3 | −10,6 / −16,5 / −16,8 | **−4,9 / −12,6 / −15,1** ✘ |
| polegar 1/2/3 | +14,0 / −10,0 / −13,7 | +15,7 / **−10,8 / −16,5** ✘ |
| palma | −9,3 | −4,2 ✘ |

Leitura dos números:
- **O médio move a haste.** O `props.montar` põe o eixo do cajado no centro do
  círculo que passa pelas juntas do médio. Abrir o médio 5° tirou a haste ~4 mm
  de dentro da palma (de −9,3 para −4,2) e resolveu o indicador e o anelar
  (0,2–1,5 mm). Por isso o médio fica com 7–10 mm de vão nas falanges 2 e 3. Nas
  8 combinações do médio testadas, essa foi a melhor.
- **Na faixa de ±5° não há solução para o mínimo, o polegar e a palma.**
  - O mínimo curva num raio de ~24 mm em volta de uma haste de 18,5 mm de raio
    e atravessa a madeira com qualquer ajuste de ±5°, inclusive girando em X ou
    Y. A melhor busca ampla foi 20/25/30, ainda com −3 mm.
  - O polegar não está no design e fica reto (T-pose), dentro da haste. Com
    `RightHandThumb1 [-20,0,0]`, as folgas ficariam +19/+1,6/+3,7 mm.
- **Nos closes a −30° e a +30° nada disso aparece.** O polegar e a face de
  dentro do mínimo ficam escondidos pela haste. A mão lê como "fechada na
  haste". Mesmo assim, os números ficam fora do pedido (ver Dúvidas).
- O relatório do props.py (`pega.fracao_vertices_mao_dentro`) caiu de 0,14 para
  0,06.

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
- `habito_tronco` e `meias` são cascas sem espessura (sem Solidify). A bota de
  `pes_panos` também é uma superfície sem espessura. Só as tiras por cima dela
  têm espessura real (5,5 mm). O material não usa backface culling, então não
  aparecem buracos.
- A necrose e as manchas de tinta das mãos são **zonas de material** da pele, não
  cascas. O limite entre a pele e a necrose segue as arestas do MakeHuman (perto
  do cotovelo). Uma transição suave fica para a textura.
- As veias acesas são tubos sobre a pele, pesados como a pele. No punho muito
  torcido elas acompanham a pele, sem ficar rígidas.
- `cinto_corda` usa **vestir com os pesos da saia**, não `prender` em Hips. O anel
  na cintura sai 100% Hips, igual ao prender, mas as pontas penduradas seguem a
  coxa e não atravessam a saia no passo.
- Pele, capuz, hábito do peito, meias, cinto e ossos da estola perderam as faces
  que nenhuma câmera vê em 5 poses de teste. Uma pose muito fora delas (por
  exemplo, o capuz arrancado ou a cabeça virada mais de 35° com a câmera rente
  ao chão) pode mostrar o vazio onde estava a nuca.
- O cordão do crânio pequeno está na peça `cranio_cinto`
  (`cinza_mortalha__corda`). O aro e a tira do tinteiro estão em
  `tinteiro_chifre`.
- Não há arame no crânio do abade (opcional no design). A mandíbula está na mesma
  peça do crânio, 8 mm abaixo (boca entreaberta).
- A mozeta não tem rasgos verticais separados: 3 das 15 pontas são longas e finas.
- O capuz tem pesos suavizados. Com giros de cabeça muito grandes (>30°), a borda
  pode encostar na mozeta.
- O livro é rígido em Hips. Com a coxa esquerda muito levantada (75° no
  rig_teste), a saia passa por trás dele. Isso fica para a cadeia
  `sec_corrente_*` → `sec_livro` do Animador.

## Pendências futuras (abaixo do guia `personagem-realista.md`)
- **LODs:** não há `_LOD1`/`_LOD2`. A sugestão é um Decimate (collapse) em cópias
  da `roupa`, dos props e das almas, com o rosto e as mãos protegidos, exportadas
  no FBX com os sufixos. No `.glb`, o Godot 4 gera os LODs sozinho na
  importação.
- **Córnea e tearline:** os olhos são emissivos (16) e não têm calota de córnea
  brilhante separada nem tearline. Isso é coerente com a luz espectral, mas fica
  abaixo do checklist.
- **Materiais:** são 19 (10 cores e 9 variantes de superfície do design), e o guia
  pede ≤ 8 por personagem. As 5 malhas dão 27 pares malha × material (draw
  calls). Para descer, seria preciso um atlas que unisse as variantes de mesma
  cor (por exemplo, `tinta_preta`, `__couro`, `__madeira` e `__chifre` num
  material só, com a textura diferenciando). Isso é decisão do Designer e do
  Artista de materiais.
- **Ossos secundários:** a barra, a mozeta, o capuz e a cadeia corrente → livro
  (e a campainha, se o Diretor quiser) ficam com o Animador. As malhas já estão
  prontas para isso (atributo `peca`, ilhas separadas).
- **Dobras:** não há dobras de tensão na geometria. Elas ficam para o normal map
  do Artista de materiais.
- **`<slug>_mixamo.fbx`** só com os 52 ossos: vai ser necessário quando entrarem os
  ossos `sec_`.

## Dúvidas para o Diretor e o Designer
As dúvidas da rodada 3 (posições do crânio do cinto, do tinteiro e do livro, e a
técnica de `pes_panos`) foram resolvidas no `design.json` e no `props.py`. Ficam
estas:
1. **Pega do cajado: o mínimo, o polegar e a palma não fecham em ±5°.** Os números
   estão em "Pega do cajado". Propostas para o Designer e o Artista de props:
   - mínimo em ~20/25/30 (−20/−25/0 em relação ao design);
   - polegar entrando no design como `RightHandThumb1 [-20,0,0]` (+1,6 a +3,7 mm);
   - haste ~5 mm mais longe da palma: deslocar o `punho` no `props.montar`
     ou afinar a pega para Ø 32 mm.

   Feito isso, o indicador e o anelar teriam que fechar de 5° a 10° de novo. Nos
   closes não aparece nenhum dedo atravessando, mas os números não batem com
   "nenhum dedo dentro da haste".
2. **A nota do `pose_notas` "mexer nos dedos não move o cajado" não vale para o
   médio:** o `props.montar` calcula o eixo da haste pelas juntas do médio. Aqui,
   −5° no médio afastou a haste ~4 mm da palma.
3. **Variantes nas peças do Modelador:** apliquei as `cor` que o `design.json`
   pede agora: barba `cinza_mortalha__pelo`, mozeta `cinza_mortalha__la`, cinto
   `cinza_mortalha__corda`, pontas e manchas `tinta_preta__pele`. Até o #11
   elas usavam a cor-base. A cor e o hex são os mesmos e só o nome muda. Se o
   Diretor quiser os nomes antigos, basta trocar o `PR.mat(...)` por `m[...]`.
4. **Densidade de UV dos props:** juntar os props pediu reempacotar o UV, e a
   densidade caiu de 1 062 para 604 px/m (texturas de 1024 px), ainda acima dos
   ~512 px/m do guia para 3ª pessoa. Se o Artista de materiais quiser 1 062 com
   detalhe só tileable (sem bake único), dá para voltar a um quadrado por prop
   com deslocamentos inteiros de UV (estilo UDIM).

## Instruções de uso
O personagem sai em **5 malhas skinned** (`corpo`, `roupa`, `cajado`,
`acessorios`, `almas`) com um esqueleto só. Os props são malhas com 100% de peso
no osso de cada um, não objetos filhos de osso. Por isso as engines os tratam como
qualquer `SkinnedMesh`.
- **Godot 4:** importe o `.glb`. Em *Import → Skeleton3D → Retarget*, use
  `BoneMap` com `SkeletonProfileHumanoid`. O perfil reconhece os nomes Mixamo
  (`mixamorig:*`), e as animações Mixamo e humanoides podem ser
  reaproveitadas. Para esconder o cajado (desarmado) ou as almas (efeito
  desligado), use `visible = false` no `MeshInstance3D` correspondente.
- **Unity:** importe o `.fbx` e, em *Rig*, escolha *Animation Type = Humanoid* e
  *Avatar Definition = Create From This Model*. O mapeamento dos ossos Mixamo é
  automático. Os materiais vêm com as cores da paleta. Para a luz dos olhos, do
  crânio e das almas, ative *Emission* nos materiais `olhos` e `espectral`. Cada
  malha vira um `SkinnedMeshRenderer`, e o cajado e as almas podem ser
  desligados à parte.
- **Mixamo:** envie o `venancio-cardo.fbx`. O esqueleto já tem nomes Mixamo e
  pesos, então o Mixamo usa o rig existente e pula o auto-rig. Baixe as animações
  "Without Skin" ou "With Skin" em FBX.
- **Web (three.js):** carregue com `GLTFLoader` e anime com `AnimationMixer`
  (`SkinnedMesh`, 4 influências por vértice):
  ```js
  new GLTFLoader().load('venancio-cardo.glb', (g) => scene.add(g.scene));
  ```
  As partes emissivas usam `emissive` e `emissiveIntensity` do glTF. Um
  `UnrealBloomPass` deixa os olhos e as almas com brilho. Para achar uma malha,
  use `g.scene.getObjectByName('cajado')`.
