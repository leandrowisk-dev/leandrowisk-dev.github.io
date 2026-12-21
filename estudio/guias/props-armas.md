# Guia de props e armas (padrão AAA)

Guia do **Artista de props** e do **Revisor**. Reúne o que estúdios AAA e artistas de hard surface publicam sobre armas e objetos de jogo, adaptado ao nosso pipeline: `bpy` sem interface, Cycles em CPU e `.glb` para Godot, Unity e web. As fontes estão no fim. Onde a fonte é um fórum ou a opinião de um artista, o texto diz isso.

---

## 1. Princípios (e o porquê de cada um)

1. **Três escalas de forma, nessa ordem.**
   - Forma primária: a silhueta.
   - Forma secundária: guarda, pomo, anéis, amarras, cantoneiras.
   - Forma terciária: rebites, lascas, costuras, gravações.

   *Por quê:* na câmera de jogo, o jogador lê primeiro a silhueta. Detalhe pequeno sem forma grande forte vira ruído. A ideia vem da regra das três escalas (Neil Blevins / Creative Shrimp): o primário define a silhueta, o secundário a individualidade e o terciário a história. Monte o bloco grosso, confira a `silhueta.png` e só depois desça de escala.
2. **Ritmo grande/médio/pequeno.** Divida as formas em proporções desiguais (cerca de 70/30, nunca 50/50): lâmina longa e cabo curto, cabeça do cajado grande e anéis finos. *Por quê:* divisões iguais deixam o objeto monótono. É um princípio clássico de composição.
3. **Nenhuma aresta perfeita.** Toda aresta dura leva chanfro (bevel) com pelo menos 2 a 3 segmentos e normais ponderadas (weighted normals). *Por quê:* no mundo real nada tem quina de 90° com raio zero. O chanfro pega um filete de luz (highlight) que revela a forma. Sem ele, o objeto parece plástico ou CG barato.
4. **Weighted normals no lugar de muita geometria.** Uma malha média (mid-poly), com chanfros pequenos e normais ponderadas pela área das faces, dá sombreado limpo sem bake. *Por quê:* as faces grandes "mandam" na normal e o gradiente fica preso no chanfro. Isso elimina as manchas escuras do sombreamento suave. Num fórum do Polycount, artistas dizem que Star Citizen e jogos de corrida usam muito essa técnica e que algumas equipes de armas já dispensam o bake. *(Relato de fórum, não documento oficial.)*
5. **Escala real primeiro, trapaça consciente depois.** Modele em metros, com medidas históricas (seção 2). Se for preciso exagerar para ler na câmera, exagere de propósito e anote em `props.md`. *Por quê:* objeto em escala errada denuncia amadorismo na hora em que entra na mão do personagem. Até os AAA trapaceiam, mas de forma consciente: em God of War (2018), o machado do Kratos fica cerca de 20% maior na mão do que nas costas, segundo o animador Robert Morrison.
6. **A pega manda.** A origem do prop fica no centro da pega. O cabo tem diâmetro de mão humana (25–40 mm) e comprimento que caiba a mão (≈ 10–11 cm por mão). *Por quê:* o animador e a engine prendem o objeto pela origem. Com um cabo de diâmetro errado, os dedos atravessam o cabo ou a mão flutua em volta dele.
7. **Material conta a história do uso.** O desgaste aparece onde há contato: no gume, na pega, nas quinas, nos cantos do livro e no fundo da ponteira do cajado. *Por quê:* desgaste uniforme parece filtro. Em The Last of Us Part II, a Naughty Dog queria que cada asset tivesse "uma história rica" e mostrasse o tempo que passou por ele. Reparos (amarra nova sobre cabo rachado, rebite trocado de outro metal) contam mais que sujeira.
8. **Gaste triângulos no que aparece.** Gaste na silhueta, nas curvas grandes e no que fica perto da câmera (cabeça do cajado, guarda). Economize no que fica escondido (o miolo do cabo dentro da mão, as faces internas). *Por quê:* em ranking de artista citado no 80 Level, o orçamento vai primeiro para silhueta e formas grandes, depois para o que deforma e só por último para o detalhe.
9. **Coisa pendurada é osso, não malha solta.** Corrente, cordão, livro preso e sino precisam de uma **cadeia de 2 a 5 ossos** extras no esqueleto, e a engine faz o balanço com spring bones. *Por quê:* física por elo, com rigidbody em cada elo, é cara e instável. Os estúdios simulam ossos: no Diablo III, segundo Erin Catto na GDC 2012, os props físicos são ragdolls de ossos para manter poucas draw calls. O AnimDynamics da Unreal foi feito para colares, pulseiras e fios.
10. **UV com densidade de texel coerente.** Todos os props de um personagem seguem a mesma densidade de pixels por metro, com margem entre as ilhas. *Por quê:* um cabo nítido ao lado de uma lâmina borrada quebra a ilusão, e sem margem a cor vaza entre ilhas nos mipmaps.
11. **Referência real, não de jogo.** Comece por objetos de museu e réplicas, não por armas de outros jogos. *Por quê:* copiar arma de jogo copia também as simplificações dela. A FromSoftware baseou o escudo de duas lâminas de Elden Ring: Shadow of the Erdtree num escudo de duelo histórico.

---

## 2. Números de referência

### Medidas de objetos medievais

| Objeto | Medida | Fonte |
|---|---|---|
| Espada de uma mão (arming sword) | ~90 cm no total, lâmina de 70–80 cm, ~1,1 kg | Wikipedia, "Arming sword" |
| Espada tipo XII (Oakeshott) | ~97 cm no total, pega de ~11 cm, ~1,2 kg | myArmoury, "Spotlight: Type XII" |
| Espada longa (longsword) | ~110 cm no total (80–110), 1–1,5 kg | Wikipedia, "Longsword" |
| Espada longa XIIIa (pega) | pega de 17–23 cm (para duas mãos) | Wikipedia, "Oakeshott typology" |
| Adaga rondel | 30–45 cm no total; exemplar do British Museum: 55,3 cm e 366 g | myArmoury, "Spotlight: Rondel Dagger"; British Museum |
| Bastão (quarterstaff) | 1,8–2,7 m; Swetnam (1615): 2,1–2,4 m | Wikipedia, "Quarterstaff" |
| Cajado de caminhada | 1,6–2,0 m (≈ altura do ombro ao topo da cabeça) | prática do estúdio (`props.md`) |
| Diâmetro de cabo (pega de força) | 25–40 mm; 30–40 mm é o mais confortável | estudos de ergonomia do NIOSH/CDC |
| Livro de horas | 11 × 8 cm a 16 × 12 cm | Bibl. Dartmouth (Rauner); UBC |
| Códice grande | Codex Calixtinus: 30 × 22 cm; Cantigas (códice rico): 49 × 33 cm | Medievalists.net |
| Livro de cinto (girdle book) | 10–13 × 7,5–9,6 cm, com a extensão de couro de 21–30 cm | Wikipedia, "Girdle book"; Spencer Library (KU) |
| Sino de mão | 12–14 cm de altura e ~9,4 cm de diâmetro | V&A (O127696); Brooklyn Museum; MFA Boston |

Regra prática: **confira o prop contra a altura do personagem.** Num humano de 1,75 m, a espada longa vai do chão até perto do quadril, e o cajado de caminhada passa do ombro.

### Orçamento de triângulos

Não existe número universal: ele depende da distância da câmera e da plataforma.

| Caso | Faixa | Fonte |
|---|---|---|
| Arma em primeira pessoa (AAA) | alvo de ~20 mil e teto de 30 mil | artista no 80 Level |
| Arma de herói em terceira pessoa (estilo hero shooter) | 10–15 mil | fórum da Unreal *(relato)* |
| Arma ou escudo equipado em RPG de terceira pessoa | 2–3 mil | fórum da Nexus (Skyrim) *(estimativa de modder)* |
| Espada em plataforma de UGC | ideal de 500 e máximo de 5 mil | docs da Nifty Island |
| Personagem principal inteiro, LOD0 | 35–70 mil | CRYENGINE, Hunt: Showdown |

**Faixas do estúdio para props de personagem em terceira pessoa:**

| Prop | Triângulos |
|---|---|
| Arma principal ou cajado | 3–8 mil |
| Prop secundário (livro, sino, frasco) | 0,5–3 mil |
| Corrente | ≤ 1,5 mil (elos low-poly) |

Some tudo e respeite o `limite_triangulos` do `design.json`.

### Densidade de texel

| Câmera | px/m | Fonte |
|---|---|---|
| Visão de cima / isométrica | 128–256 | 80 Level |
| Terceira pessoa | ~512 | 80 Level; Polycount ("512 por metro é razoável") |
| Primeira pessoa / close-up | ~1024 (≈ 10 px/cm) | 80 Level; Polycount |

Para conferir a textura: `px/m × comprimento (m)` = pixels que o objeto ocupa na textura. Um cajado de 1,8 m a 512 px/m pede 921 px de comprimento, e cabe numa textura de 1024 se a ilha ficar deitada no sentido do comprimento.

### Física de coisa pendurada

Um pêndulo de comprimento `L` balança com período `T ≈ 2π√(L/g)`:

| Comprimento | Período |
|---|---|
| Cordão de 30 cm | ~1,1 s |
| Corrente de 60 cm | ~1,55 s |

Use esses tempos para conferir se o balanço da engine parece real. Objeto pesado (livro, sino) balança com pouco atraso e para rápido. Objeto leve (fita, borla) atrasa mais e treme.

---

## 3. Checklists

### Artista de props (antes de entregar)
- [ ] Juntei referência real (museu ou réplica) e anotei as medidas no `props.md`.
- [ ] Bloquei a forma grossa e conferi a `silhueta.png` antes de detalhar.
- [ ] Há as três escalas: silhueta, peças médias e detalhe pequeno.
- [ ] Apliquei a escala (`transform_apply`) antes de chanfrar.
- [ ] Toda aresta dura tem chanfro (2–3 segmentos) e o objeto tem Weighted Normal.
- [ ] A origem está na pega, +Z é o comprimento, e as medidas batem com a seção 2.
- [ ] O cabo tem 25–40 mm de diâmetro. No render de perto, de dois ângulos, os dedos não atravessam o cabo e o cabo não flutua.
- [ ] Peças penduradas caem na vertical na T-pose e têm cadeia de ossos (`<prop>_01..03`) com pesos suaves, não `prender` rígido.
- [ ] UV sem sobreposição, margem ≥ 0,01 (2048 px → ~20 px) e densidade igual entre props (±10%).
- [ ] O desgaste está nos pontos de contato, com pelo menos um reparo ou marca de uso que conte a história do roteiro.
- [ ] Triângulos por prop anotados, e a soma cabe no `limite_triangulos`.
- [ ] Cada prop sai como `.glb` avulso (origem na pega, normais exportadas).
- [ ] `inspecionar_glb.py` dá `"problemas": []`.

### Revisor
- [ ] A silhueta do prop se lê sozinha, em preto, na `silhueta.png`.
- [ ] As medidas são plausíveis em relação à altura do personagem (seção 2). Se houver exagero, ele está justificado no `props.md`.
- [ ] Há filete de luz nas arestas do `preview.png`, sem quinas "de plástico" nem manchas pretas de sombreamento.
- [ ] Na pega, em close de dois ângulos, nenhum dedo atravessa e não há vão.
- [ ] Os objetos pendurados estão na vertical, o cordão não é uma vareta reta e há ossos para o balanço.
- [ ] O desgaste não é uniforme: ele está onde a mão e o chão tocam.
- [ ] A densidade de texel é coerente entre os props e com o corpo.
- [ ] Os triângulos estão dentro do orçamento e gastos no que aparece.
- [ ] Os props seguem a paleta, sem cor nova.

---

## 4. Erros de amador (e a correção)

| Erro | Correção |
|---|---|
| Quina de 90° sem chanfro ("plástico") | Bevel de 2–3 segmentos com `harden_normals` e Weighted Normal |
| Chanfro de 1 segmento e largo, com curva facetada | Mais segmentos e `profile` 0,5–0,7. Chanfro estrutural grande vira geometria de verdade |
| Chanfro em objeto com escala não aplicada (fica oval ou de largura errada) | `transform_apply(scale=True)` antes do Bevel |
| Sombreamento suave com manchas escuras em faces grandes | Weighted Normal (`FACE_AREA`, `keep_sharp`) e arestas duras marcadas |
| Escala "no olho" (espada de 1,6 m, livro do tamanho de um tijolo) | Medidas da seção 2 e comparação com a altura do personagem |
| Cabo grosso como um cano (60 mm) ou fino como um lápis | 25–40 mm de diâmetro |
| Detalhe antes da forma (rebites numa silhueta mole) | Bloco grosso e silhueta primeiro, depois a escala média, depois a pequena |
| Divisões 50/50 (cabo do tamanho da lâmina) | Proporções desiguais, cerca de 70/30 |
| Desgaste espalhado por igual, como um filtro | Desgaste só nos pontos de contato e onde a água e a sujeira se acumulam |
| Corrente como cilindro rígido ou vareta | Elos em array sobre curva, pendurados pela gravidade e com ossos para o balanço |
| Física de rigidbody em cada elo | Cadeia de 2–5 ossos com spring bone na engine |
| Densidade de texel diferente entre peças | Normalizar a escala das ilhas (receita 5.6) e empacotar juntas |
| Ilhas de UV coladas, com a cor vazando no mipmap | `island_margin` de 0,01–0,02 |
| Triângulos no miolo escondido e silhueta poligonal | Mais lados no que forma a silhueta (curvas de lâmina, anéis) e menos no interior |
| Faces internas e geometria escondida dentro de outra peça | Apagar o que nunca aparece |
| Origem no centro do bounding box | Origem na pega ou no ponto de fixação |

---

## 5. Como fazer no bpy

Receitas testadas no `bpy` 5.3.1 deste ambiente. Sempre que possível, use modificadores e aplique-os só na exportação (`export_apply=True`).

### 5.1 Bevel com segments e profile
```python
import bpy, math
bpy.ops.object.transform_apply(scale=True)          # SEMPRE antes do bevel
bv = obj.modifiers.new("chanfro", "BEVEL")
bv.width = 0.003            # metros: 2–4 mm em metal pequeno, 4–8 mm em madeira
bv.segments = 3             # 2–3 em terceira pessoa; 4+ só em close-up
bv.profile = 0.7            # 0.5 = redondo; >0.5 = mais "cheio" e menos chanfrado
bv.limit_method = 'ANGLE'
bv.angle_limit = math.radians(30)   # só arestas mais vivas que 30°
bv.miter_outer = 'MITER_ARC'        # cantos de 3 arestas mais limpos
bv.use_clamp_overlap = True         # evita o chanfro atravessar faces vizinhas
bv.harden_normals = True            # trava a normal das faces planas
bv.face_strength_mode = 'FSTR_AFFECTED'  # alimenta o Weighted Normal
```
O chanfro precisa ter pelo menos ~1 px na tela, na distância de jogo. Se sumir no `preview.png`, ele está estreito demais. Para chanfrar só algumas arestas, use `limit_method='WEIGHT'` e o atributo `bevel_weight_edge` nas arestas.

### 5.2 Weighted Normal
```python
bpy.ops.object.shade_smooth()
wn = obj.modifiers.new("normais", "WEIGHTED_NORMAL")
wn.mode = 'FACE_AREA'        # faces grandes mandam
wn.weight = 50               # 50 = neutro; mais alto acentua faces grandes
wn.keep_sharp = True         # respeita arestas marcadas como duras
wn.use_face_influence = True # usa a força de face que o Bevel gravou
```
A ordem importa: Bevel → (Solidify) → Weighted Normal **por último**. A partir do Blender 4.1 não existe mais `mesh.use_auto_smooth`, e as normais custom funcionam direto. Para arestas duras por ângulo, use `bpy.ops.object.shade_auto_smooth(angle=math.radians(35))`, que cria um modificador de nós "Smooth by Angle". Ele precisa ficar **antes** do Weighted Normal. `mesh.set_sharpness_by_angle` não existe no 5.3.

### 5.3 Solidify (capa de livro, lâmina fina, folha de metal, alça de couro)
```python
s = obj.modifiers.new("espessura", "SOLIDIFY")
s.thickness = 0.003          # couro de capa: 2–4 mm; chapa: 1–2 mm
s.offset = -1                # cresce para dentro (não muda a medida externa)
s.use_even_offset = True     # espessura constante nas dobras
s.use_rim = True             # fecha a borda (sem isso a peça fica oca de lado)
```
Ponha o Solidify antes do Bevel se a borda grossa também precisar de chanfro.

### 5.4 Curva para corrente ou cordão (caindo com gravidade)
```python
cd = bpy.data.curves.new("cordao", "CURVE"); cd.dimensions = '3D'
sp = cd.splines.new('BEZIER'); sp.bezier_points.add(2)      # 3 pontos
for bp, p in zip(sp.bezier_points, [topo, meio_caido, ponta]):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
curva = bpy.data.objects.new("cordao", cd); bpy.context.collection.objects.link(curva)
# cordão liso: cd.bevel_depth = 0.003; cd.bevel_resolution = 2; depois converter em malha
```
Na T-pose, o ponto de fixação fica no corpo e a ponta fica **na vertical abaixo dele** (mesmo X/Y, Z menor). Uma leve barriga no meio (`meio_caido` deslocado 1–2 cm) tira a cara de vareta. Converta para malha com `bpy.ops.object.convert(target='MESH')` antes de exportar.

### 5.5 Array de elos sobre a curva
```python
# dois elos: um deitado e outro girado 90° em Y, 0,022 m adiante, unidos num objeto "par"
# elo: toro com major_radius=0.008, minor_radius=0.0018, 12×6 segmentos, escala Y 1.6
ar = par.modifiers.new("elos", "ARRAY")
ar.fit_type = 'FIT_CURVE'; ar.curve = curva
ar.use_relative_offset = False
ar.use_constant_offset = True
ar.constant_offset_displace = (0, 0.044, 0)   # passo do par = 2 × vão interno do elo (2×(0.0128−0.0018))
cu = par.modifiers.new("seguir", "CURVE"); cu.object = curva; cu.deform_axis = 'POS_Y'
```
O orçamento sobe rápido: um elo de 12×6 lados tem 144 triângulos. Em terceira pessoa, use 8×4 lados (64 triângulos por elo) ou troque elos ao longe por um cilindro com textura de corrente com alfa.

**Para balançar na engine:** ponha uma cadeia de ossos no esqueleto e pese a malha nela, em vez de chamar `prender`:
```python
def cadeia_de_ossos(arm, pai, nome, topo, base, n=3):
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones; ant = eb[pai]; nomes = []
    for i in range(n):
        b = eb.new(f"{nome}_{i+1:02d}")
        b.head = topo.lerp(base, i/n); b.tail = topo.lerp(base, (i+1)/n)
        b.parent = ant; b.use_connect = i > 0; ant = b; nomes.append(b.name)
    bpy.ops.object.mode_set(mode='OBJECT'); return nomes
# pesos: para cada vértice, t = posição ao longo de topo→base (0..n);
# osso int(t) recebe 1-frac(t) e o seguinte recebe frac(t). Depois, modificador Armature.
# O objeto pesado (livro, sino) vai 100% no último osso.
```
Na engine:

| Engine | Ferramenta | Como configurar |
|---|---|---|
| Godot 4.4+ | `SpringBoneSimulator3D` | Filho do `Skeleton3D`, com colisões próprias (`SpringBoneCollision3D`) |
| Unity | Magica Cloth 2 (modo Bone Spring), JigglePhysics ou Dynamic Bone | — |
| Unreal | AnimDynamics ou RigidBody no Anim Blueprint | — |

Não anime à mão os ossos simulados: a animação sobrescreve a física.

### 5.6 Smart UV Project com margem e densidade de texel
```python
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02,
                         area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')

def texel_px_m(obj, tex=2048):          # densidade média do objeto
    import bmesh; bm = bmesh.new(); bm.from_mesh(obj.data); uv = bm.loops.layers.uv.active
    a3 = sum(f.calc_area() for f in bm.faces); a2 = 0.0
    for f in bm.faces:
        p = [l[uv].uv for l in f.loops]
        a2 += sum(abs((p[i]-p[0]).cross(p[i+1]-p[0]))/2 for i in range(1, len(p)-1))
    bm.free(); return math.sqrt(a2 / a3) * tex
```
O `smart_project` sempre estica as ilhas para preencher o quadrado 0–1. Num prop pequeno, isso dá uma densidade enorme: a caixa de teste deu 2861 px/m. Para todos os props do personagem ficarem iguais:
1. Selecione os props juntos em modo de edição e rode `bpy.ops.uv.pack_islands(margin=0.01)` para eles dividirem um atlas.
2. Meça com `texel_px_m` e escale as UVs por `alvo / atual` em volta de (0,5; 0,5).
3. Se a densidade passar do alvo, use uma textura menor.

Costuras manuais (`bpy.ops.mesh.mark_seam` + `bpy.ops.uv.unwrap`) dão ilhas melhores em cilindros (cabo, cajado): faça uma costura reta ao longo do lado que fica virado para a palma.

### 5.7 Exportar sem perder as normais
```python
bpy.ops.export_scene.gltf(filepath=str(caminho), export_format='GLB',
                          use_selection=True, export_normals=True, export_apply=True)
```
Com `export_apply=True`, o exportador aplica os modificadores (Bevel, Weighted Normal e Array) e grava as normais custom no `.glb`. O Godot e a Unity as leem. Os avisos de Draco e MeshOptimizer ausentes no log são inofensivos.

---

## 6. Exemplos de jogos e o que aprender

| Jogo (estúdio) | O que aprender |
|---|---|
| **God of War (2018)**, Santa Monica | O Machado Leviatã foi pensado "como um carro", com peças trocáveis. Isso mostra o valor de modelar o prop em módulos (cabeça, cabo, pomo e amarras) e trocar peças. A escala é trapaceada (~20% maior na mão) para ler na câmera, de propósito |
| **The Last of Us Part II**, Naughty Dog | Cada objeto tem história e mostra o tempo que passou. Por isso, desgaste e reparo vêm do roteiro, não de um filtro. Props virou um departamento próprio na Naughty Dog |
| **Elden Ring / Shadow of the Erdtree**, FromSoftware | Armas fantásticas partem de armas reais (o escudo de duas lâminas vem do escudo de duelo histórico). Primeiro a referência histórica, depois o exagero |
| **Diablo IV**, Blizzard | A Blizzard elogia designs que fazem uma leitura clara na câmera do jogo e formam uma silhueta familiar. A paleta é mais sombria e fundamentada que a do Diablo III: o realismo é "na medida", com silhueta forte |
| **Diablo III**, Blizzard (Erin Catto, GDC 2012) | Props físicos como ossos de ragdoll, para manter poucas draw calls. É o modelo para correntes e penduricalhos |
| **Sunset Overdrive**, Insomniac (GDC 2015) | "The Ultimate Trim": uma trim sheet padronizada, com layout de normal map, acelera a produção e economiza memória. Vale para molduras, cantoneiras, faixas de metal e couro repetidas entre props |
| **Star Citizen** *(relato de fórum)* | Mid-poly com chanfros pequenos e weighted normals, sem bake, no hard surface. É o caminho mais compatível com o nosso pipeline por script |

---

## 7. Fontes

As páginas do 80 Level e do Polycount não abriram neste ambiente (rede bloqueada). O conteúdo delas veio dos resumos da busca. Vale reler as páginas quando a rede permitir.

- 80 Level: [Thoughts on Weapons for Games](https://80.lv/articles/thoughts-on-weapons-for-games) · [How to make a weapon look realistic](https://80.lv/articles/breakdown-how-to-make-a-weapon-look-realistic-and-eye-catching) · [Weapon art tips: high poly, UVs, texturing](https://80.lv/articles/weapon-art-tips-high-poly-uvs-texturing) · [Plasma AKM breakdown](https://80.lv/articles/weapon-art-plasma-akm-production-breakdown) · [Mid-poly workflow in UE5](https://80.lv/articles/creating-assets-within-the-mid-poly-workflow-in-ue5/) · [How Naughty Dog created the world of TLOU Part II](https://80.lv/articles/how-naughty-dog-created-the-immersive-world-of-the-last-of-us-part-ii)
- Polycount: [Weighted normals / mid-poly workflow](https://polycount.com/discussion/238054/weighted-normals-mid-poly-workflow-clarification) · [Tag weighted-normals](https://polycount.com/discussions/tagged/weighted-normals) · [Texel density and units](https://polycount.com/discussion/192294/texel-density-and-units-in-depth) · [Assets bonitos sem custo alto](https://polycount.com/discussion/239030/how-do-you-keep-3d-assets-looking-good-without-making-them-too-expensive-for-a-game)
- GDC: [The Ultimate Trim, Sunset Overdrive (Morten Olsen, 2015)](https://gdcvault.com/play/1022323/The-Ultimate-Trim-Texturing-Techniques) · [Erin Catto, Ragdolls (GDC 2012)](https://box2d.org/files/ErinCatto_Ragdolls_GDC2012.pdf)
- Estúdios: [Jane Mullaney, Naughty Dog](https://www.naughtydog.com/blog/jane_mullaney) · [Lemon Sky, TLOU Part II](https://www.lemonskystudios.com/case-studies-games/the-last-of-us-part-ii) · [GamesRadar, o machado de God of War](https://www.gamesradar.com/uk/how-god-of-wars-combat-team-made-kratos-new-axe-feel-so-good) · [Screen Rant, tamanho do machado](https://screenrant.com/god-of-war-developer-kratos-axe-size) · [Santa Monica, filosofia do machado](https://powerup-gaming.com/2018/03/31/god-of-war-leviathan-axe) · [PC Gamer, armas de Shadow of the Erdtree](https://pcgamer.com/elden-ring-director-says-the-expansions-new-weapons-are-a-main-selling-point-including-double-bladed-shields-reverse-grip-ninja-swords-and-acrobatic-martial-arts) · [Blizzard, Diablo IV quarterly update (jun/2021)](https://news.blizzard.com/diablo4/23665024) · [GameSpot, direção de arte de Diablo IV](https://gamespot.com/articles/diablo-4s-art-direction-emphasizes-hand-crafted-details-plenty-of-customization-and-just-enough-realism/1100-6493411/)
- Orçamentos: [CRYENGINE Character Budgets](https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756816/pages/23307976) · [Unreal forum, polígonos de armas](https://forums.unrealengine.com/t/recommended-poly-count-for-player-models-and-weapons/7497) · [Nexus forum (Skyrim)](https://forums.nexusmods.com/topic/512714-what-is-a-good-poly-count-for-a-model) · [Nifty Island, armas](https://docs.niftyisland.com/creator/modeling/weapons/)
- Erros comuns: [CG Master Academy, primeira arma hard surface](https://www.cgmasteracademy.com/blog/how-to-model-your-first-hard-surface-weapon-from-common-mistakes-to-technical-triumphs) · [Packt, erros que impedem o fotorrealismo](https://www.packtpub.com/product/3d-environment-design-with-blender/9781803235851) · [Composição: primário, secundário e terciário](https://steveyang.readthedocs.io/Modeling/123/)
- Blender: [Weighted Normal Modifier (manual 5.1)](https://docs.blender.org/manual/en/5.1/modeling/modifiers/normals/weighted_normal.html) · [Notas do 4.1, fim do Auto Smooth](https://developer.blender.org/docs/release_notes/4.1/modeling/) · [Bug do harden normals no Python](https://developer.blender.org/T58113)
- Engines: [Godot SpringBoneSimulator3D](https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html) · [godot-jigglebones](https://github.com/yaelatletl/godot-jigglebones) · [Unreal AnimDynamics](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-animdynamics-in-unreal-engine) · [Unity JigglePhysics](https://github.com/naelstrof/JigglePhysics) · [Magica Cloth (fórum da Unity)](https://discussions.unity.com/t/released-magica-cloth/773425?page=37)
- Armas históricas: [Oakeshott typology](https://en.wikipedia.org/wiki/Oakeshott_typology) · [myArmoury, Type XII](https://myarmoury.com/feature_spotxii.php) · [myArmoury, Type XIII](https://myarmoury.com/feature_spotxiii.php) · [Arming sword](https://wikiwand.com/en/Arming_sword) · [myArmoury, Rondel Dagger](https://myarmoury.com/feature_spot_rondel.php) · [British Museum H_1881-0802-129](https://www.britishmuseum.org/collection/object/H_1881-0802-129) · [Quarterstaff](https://en.wikipedia.org/wiki/Quarterstaff)
- Ergonomia: [Optimal Cylindrical Handle Diameter (CDC)](https://stacks.cdc.gov/view/cdc/197408) · [Handle size by hand size (CDC)](https://stacks.cdc.gov/view/cdc/196025)
- Livros e sinos: [Girdle book](https://en.wikipedia.org/wiki/Girdle_book) · [Spencer Library (KU)](https://blogs.lib.ku.edu/spencer/tag/book-model) · [Dartmouth, livro de horas](https://www.dartmouth.edu/library/rauner/westmss/001910.html) · [UBC, livro de horas](https://blogs.ubc.ca/golitelboke/ubcs-book-of-hours/codicological-and-paleographical-information) · [Medievalists.net, manuscritos grandes](https://www.medievalists.net/2014/07/bigger-book-oversize-medieval-manuscripts/) · [V&A, sino O127696](https://collections.vam.ac.uk/item/O127696/bell-unknown) · [Brooklyn Museum, sino](https://brooklynmuseum.org/opencollection/print/object/169274) · [MFA Boston, sino](https://mfaboston6.emuseum.com/objects/58804/hand-bell)
