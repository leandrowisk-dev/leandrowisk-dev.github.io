# Venâncio Cardo — Prompts de imagem (design v2)

Prompts para Midjourney, DALL·E, Stable Diffusion, Flux etc. Estão em inglês, que
funciona melhor, e a linha em português acima de cada um explica a intenção. Todos
repetem o mesmo "DNA" visual (veja **Descritores fixos** no final) para manter a
consistência. Esquerda e direita são sempre as do personagem.

Estilo: **humano realista** (anatomia real, ~7,5 cabeças), igual ao modelo 3D
riggado. A curvatura e o braço estendido são pose. No prompt 6 ele aparece ereto, em
T-pose, como o .glb.

**Sobre o FLUX:** ele não usa negative prompt. Por isso os "sem" importantes já estão
escritos no texto de cada prompt ("no armor, no horn-like hood tip..."). O bloco
**Negative prompt** no fim serve para Stable Diffusion e Midjourney (`--no`). As cores
vão por nome; o hex ajuda pouco, mas não atrapalha.

Paleta v2 (escala de 4 valores e um acento):
- matte black #1F1E24 (escapulário, forro do capuz, capa do livro, haste do cajado);
- charcoal wool #3A393F (túnica, mangas, meias; dominante);
- ash grey #66635E (capuz com cauda e mozeta, corda, faixa do braço, panos dos pés,
  barba);
- old ivory bone #CBBE9C (crânio do abade, coluna de vértebras, franja, rosário);
- blackened forged iron #8A8C90 (metal, mas escuro: carepa de forja preta e ferrugem
  cobrem a maior parte; o metal só brilha nas arestas, no lábio do sino e no badalo);
- ashen grey skin #8C8580;
- necrotic blue-grey #5B6C7E (mão e antebraço direitos);
- glowing eyes #B4FFE8;
- spectral teal-green #3DFFC4 (a única cor de poder);
- dark rubric red #7A1C18 (só a fita do livro).

Regras para todas as imagens:
- Classificação 12+: sem sangue, carne podre nem ferida. Os ossos são limpos, cor de
  marfim velho, e os mortos aparecem só como chamas de luz sem rosto.
- **Pano limpo:** nada de lama, furos de traça nem pingos de cera. O pano é fosco e
  pesado, e a barra tem poucos cortes reais, nunca dente de serra.
- **Capuz sem chifre:** ogiva baixa e arredondada, com a "ponta" virando uma cauda
  longa que cai pelas costas.
- **Nada de templário:** sem armadura, cota de malha, placas, cruz no peito nem
  tabardo.
- O crânio pequeno é de um peregrino desconhecido (não de um irmão): osso mais baço e
  velho, pendurado na ponta da corda, na frente-direita.
- Nenhuma letra legível. Nada de escrita hebraica, árabe, runas nórdicas ou
  pentagramas.
- Nada de gancho de pastor, bronze nem ouro.

---

## 1. Retrato (busto, expressão característica)
*Busto realista. O capuz cinza baixo forma uma boca preta, e dela saem dois olhos verde-azulados acesos, olhando de baixo para cima. Ao lado, o crânio do abade no cajado, com as órbitas acesas (os dois pares de luz rimam), e a mão direita necrosada com as veias brilhando.*

```
Realistic dark fantasy bust portrait of Brother Venâncio Cardo, a gaunt 50-year-old Portuguese Benedictine ex-monk scribe turned necromancer in 1350, real human anatomy, neck thrust forward, an ash-grey felted wool hood (#66635E) with a soft rounded ogive top and no spike, joined to a short ash-grey shoulder cape, the hood opening is a deep matte black hole (#1F1E24 lining) that swallows the face, only the tip of a long thin nose, sparse grey stubble, gaunt ashen grey skin (#8C8580) and two glowing pale spectral teal eyes (#B4FFE8) looking up from the darkness, a matte black scapular (#1F1E24) over a charcoal wool habit (#3A393F), beside his head the clean old-ivory skull of his abbot (#CBBE9C) lashed with dark leather straps to the top of a straight blackened staff, its eye sockets glowing spectral teal-green (#3DFFC4), rhyming with his eyes, a dark matte iron funeral handbell (#8A8C90 metal darkened by black forge scale and rust) hanging under the skull's jaw, his necrotic blue-grey right forearm (#5B6C7E) bare from just above the elbow, wrapped there with an ash-grey linen band, glowing teal-green veins and black ink-stained fingertips gripping the staff, clean heavy matte cloth, the only light comes from the eyes, the skull and the veins, cool rim light, dark blue-grey background, photorealistic, 85mm, shallow depth of field, no armor, no chainmail, no cross emblem, no gore
```

## 2. Corpo inteiro, pose de apresentação, fundo liso (model sheet)
*Corpo inteiro realista de frente, na pose característica. A figura forma uma ampulheta: bloco cinza no topo (capuz com mozeta), cintura de corda e saia carvão em godê. O braço esquerdo está estendido, com a manga pendente em cortina e uma alma subindo sob a palma, e a mão direita segura o cajado com o crânio.*

```
Full-body character concept art of Brother Venâncio Cardo, front view, plain light grey studio background, soft key light from front-left and cool rim light from both sides behind, realistic 3D render style, AAA game character sheet, gaunt 50-year-old medieval Benedictine monk necromancer, Portugal 1350, lean body, real human proportions about 7.5 heads, back hunched forward about 22 degrees, neck thrust forward, eyes peering out from the hood. Strong hourglass silhouette: an ash-grey (#66635E) felted wool hood with a soft rounded ogive top and no spike, joined to a short round shoulder cape about 58 cm wide with a clean hem and a few real cuts, forming one grey block on top; deep matte black face opening (#1F1E24) with only two glowing teal eyes (#B4FFE8) and a sparse grey beard; fitted charcoal wool habit (#3A393F) cinched by an ash-grey hemp rope belt (#66635E) knotted at the front right; below the rope a full heavy ankle-length circle skirt flaring wide, clean hem with three real tears on the sides; a matte black scapular panel (#1F1E24) 28 cm wide hanging down the center front to below the knee, ending in a fringe of five small ivory finger bones (#CBBE9C). Left arm extended forward and to the side, almost horizontal, palm down, fingers half open like a claw, a wide hanging charcoal sleeve falling like a curtain about 28 cm under the forearm, a bone rosary (#CBBE9C) wrapped three times around the wrist forming a pale cuff, a small shapeless spectral teal flame (#3DFFC4) rising under the palm. Right sleeve cut off just above the elbow with an ash-grey linen band, right forearm bare, necrotic blue-grey (#5B6C7E) with thin glowing teal veins and black ink-stained fingertips, gripping a tall straight blackened ash-wood staff taller than him, topped by a clean old-ivory human skull (#CBBE9C) lashed with dark leather, eye sockets glowing teal-green (#3DFFC4), a small dark iron handbell (#8A8C90 darkened by black forge scale and rust) under its jaw. On his left hip a thick black leather codex (#1F1E24) with dark iron corners, a glowing teal sigil of a circle, cross and intertwined Latin letters V and C, page edges leaking teal light and one rubric-red silk ribbon (#7A1C18), hanging plumb from an iron chain wrapped twice around the rope. At the front right of the rope knot, one cluster: a dark horn inkwell glowing teal with a pale quill, and below it a small dull old skull of a nameless pilgrim hanging on the rope end. Feet wrapped in ash-grey linen strips. Two more small formless teal flames: one behind his left shoulder, one near the ground in front. Clean matte heavy cloth, four clear value groups: black scapular, charcoal habit, ash-grey hood and cape, ivory bones. No armor, no chainmail, no metal plates, no cross emblem, no wizard hat, no horn-like hood tip, no zigzag paper-cut hem, no mud, no gore, no gold, no purple.
```

## 3. Turnaround (frente, perfil, costas)
*Folha de turnaround realista em três vistas alinhadas na mesma escala. O perfil mostra o capuz em gota deitada com a cauda caindo e o escapulário pendendo. As costas mostram o motivo principal: a cauda do capuz aponta para a coluna de vértebras, que termina no sacro, clara sobre o painel preto.*

```
Realistic character turnaround sheet of Brother Venâncio Cardo, three views side by side: front, left profile, back, same scale, aligned on a horizontal baseline, orthographic, plain light grey background, neutral studio lighting with cool rim light, gaunt 50-year-old medieval Benedictine monk necromancer, real human anatomy about 7.5 heads tall, slightly hunched. Hourglass silhouette: ash-grey (#66635E) felted hood with a soft rounded ogive top, no spike, and a long 32 cm hood tail (liripipe) falling down the center of the back, in profile the hood reads as a teardrop lying back; short round ash-grey shoulder cape with a clean hem and a few real cuts, to mid-chest in front and upper back behind; deep matte black face opening (#1F1E24) with two glowing teal eyes (#B4FFE8); fitted charcoal wool habit (#3A393F) with a full heavy circle skirt to the ankles, clean hem, three to five real tears only on the sides and back, hem about 2 cm longer at the back; matte black scapular (#1F1E24) 28 cm wide, front and back: in front the rope belt passes over it and it ends below the knee with a fringe of five ivory finger bones; at the back the rope passes under it and it hangs free to 22 cm above the floor, carrying one vertical column of fourteen ivory vertebrae (#CBBE9C) growing larger downward and ending in a triangular sacrum, the hood tail pointing at the first vertebra; ash-grey rope belt knotted at the front right with a horn inkwell and a small dull pilgrim's skull hanging there; left arm with a wide hanging sleeve like a curtain and a bone rosary wrapped three times at the wrist; right sleeve cut above the elbow with an ash-grey linen band, necrotic blue-grey forearm (#5B6C7E) with glowing teal veins; black chained codex hanging plumb on the left hip with a glowing teal sigil and a rubric-red ribbon (#7A1C18); tall straight black staff with an ivory skull with glowing teal eye sockets (#3DFFC4) and a dark iron handbell (#8A8C90 darkened by forge scale) rising well above the hood; feet wrapped in ash-grey linen strips; photorealistic 3D modeling reference sheet, clean matte cloth. No armor, no cross emblem, no horn-like hood tip, no zigzag hem, no mud, no gore.
```

## 4. Folha de expressões (6 emoções do roteiro)
*Seis bustos realistas com o capuz um pouco recuado para mostrar o rosto cinzento e os olhos acesos. As emoções são: ternura com os mortos (falando com Tomé), rigidez com os vivos (olhar de baixo, desviando), cansaço ("eu também estou"), medo (o nome do Abade Ourique), teimosia silenciosa, e luto e culpa sozinho com o livro.*

```
Realistic expression sheet of Brother Venâncio Cardo, 50-year-old Benedictine ex-monk necromancer, six bust portraits in a 3x2 grid on a plain light background, same man and outfit in every panel: ash-grey felted wool hood (#66635E) with a soft rounded top pushed slightly back, matte black lining (#1F1E24), short ash-grey shoulder cape, black scapular over a charcoal habit (#3A393F), gaunt ashen grey face (#8C8580) with hollow cheeks and sunken temples, long thin nose with a pronounced bridge, sparse grey stubble, heavy brows angled down, mouth corners down, glowing pale spectral teal eyes (#B4FFE8). Panels: 1) tenderness, soft almost fatherly half-smile, speaking gently to a small formless teal light (#3DFFC4); 2) rigid and curt, chin down, looking up from under the hood, eyes turned away from the viewer; 3) deep exhaustion, eyelids half-closed dimming the glow, head bowed, "I am tired too"; 4) quiet fear, staring up at the clean ivory skull of his abbot on his staff (#CBBE9C), its sockets glowing teal-green; 5) silent stubbornness, a small obedient nod while the glowing eyes stay hard; 6) grief and guilt, forehead resting on a black codex (#1F1E24) with a glowing teal sigil and a dark rubric-red ribbon (#7A1C18), his necrotic blue-grey right hand (#5B6C7E) with glowing veins and black fingertips on the cover. Photorealistic, subtle facial expressions, consistent likeness and lighting, dark melancholic fantasy, no gore
```

## 5. Cena em ação (momento da história)
*Noite no claustro destelhado. Venâncio toca a campainha de ferro uma única vez e estende a mão esquerda sobre as covas. A manga pendente cai como cortina, e das covas sobem chamas verde-azuladas sem forma, entre elas o espírito de Tomé, um menino de luz com uma vela. A cauda do capuz e a coluna de ossos aparecem de 3/4 de costas.*

```
Cinematic realistic dark fantasy scene at night in a half-ruined Benedictine monastery high in a cold mountain valley between northern Portugal and Galicia, 1350, three-quarter back view: Brother Venâncio Cardo, gaunt hunched 50-year-old ex-monk necromancer with real human proportions, ash-grey felted hood (#66635E) with a soft rounded top and a long hood tail falling down his back onto a short ash-grey shoulder cape, a matte black scapular panel (#1F1E24) down his back carrying one neat column of clean ivory vertebrae (#CBBE9C) ending in a sacrum, charcoal wool habit (#3A393F) with a heavy circle skirt brushing the snow, standing among fresh simple graves in a roofless cloister, his necrotic blue-grey right forearm (#5B6C7E) bare above the elbow with glowing teal-green veins raising his tall straight black staff crowned with his abbot's clean ivory skull whose eye sockets blaze spectral teal-green (#3DFFC4), ringing the dark iron funeral handbell (#8A8C90 darkened by black forge scale and rust) under the skull exactly once, his living left arm extended palm down over the graves with a wide hanging sleeve falling like a curtain and a pale bone rosary at the wrist, from the graves small formless spectral teal flames (#3DFFC4) rise like slow embers, among them the gentle spirit of a 14-year-old novice boy made of soft cold teal light holding a candle whose flame does not melt the wax, a black chained codex hanging from the rope belt on his hip with a glowing teal sigil and one dark rubric-red ribbon (#7A1C18), in the distance clean pale animated skeletons quietly repairing the church roof with timber, ossuary wall of neatly stacked bones like a monastery bone chapel, snowy mountains and stars, all light is cold spectral teal against charcoal, black and ash-grey cloth and cold stone, eerie, tender and ominous, photorealistic film still, anamorphic, volumetric fog, no armor, no cross emblem, no blood, no gore, no rotting flesh
```

## 6. Versão "estilo do modelo 3D" (render 3D realista em T-pose, para comparar com o .glb)
*Render 3D realista do personagem como sai do modelo: corpo ereto em T-pose, luz de estúdio do guia (fundo azul-acinzentado escuro, contraluz fria), todas as peças visíveis. Em T-pose, a manga pendente cai sob o braço esquerdo horizontal. O cajado, o rosário e as almas acompanham os ossos e ficam fora da pose de apresentação.*

```
Realistic 3D character render of Brother Venâncio Cardo for a game rig, standing upright in a strict T-pose, arms straight out to the sides at shoulder height, palms facing down, legs straight with feet slightly apart, front 3/4 view, dark blue-grey studio background (#2A2D38) with a slightly lighter floor disc, warm key light from front-left, cool rim lights from both sides behind, weak studio environment, real human anatomy 1.72 m tall about 7.5 heads, thin gaunt 50-year-old Iberian man, ashen grey skin (#8C8580), hollow cheeks, sparse grey stubble, emissive pale teal eyes (#B4FFE8), ash-grey felted wool hood (#66635E) with a soft rounded ogive top only 5 cm above the skull and a 32 cm hood tail down the back, matte black lining (#1F1E24), short round ash-grey shoulder cape with a clean hem and a few real cuts, fitted charcoal wool tunic (#3A393F), full charcoal circle skirt from the rope belt to the ankles with a clean hem and three real side and back tears, simulated heavy cloth with broad folds, visible cloth thickness at the hem, left arm with a wide hanging sleeve whose curtain falls about 28 cm below the horizontal forearm, right sleeve cut 4 cm above the elbow with an ash-grey linen band, right forearm and hand necrotic blue-grey (#5B6C7E) with thin emissive teal-green veins (#3DFFC4) and black fingertips (#1F1E24), left hand ashen skin with ink-black thumb, index and middle fingertips, ivory bone rosary (#CBBE9C) wrapped three times on the left wrist with a hanging strand, matte black scapular (#1F1E24) 28 cm wide front and back, the front ending below the knee with five ivory finger bones, the back carrying a column of fourteen ivory vertebrae and a sacrum, ash-grey rope belt (#66635E) knotted at the front right with a black horn inkwell with an emissive teal mouth and a pale quill and a small dull weathered pilgrim's skull on the rope end, thick black codex (#1F1E24) about 20 by 28 by 9 cm with dark iron corners (#8A8C90 metal darkened by black forge scale and rust), emissive teal sigil and a dark red ribbon (#7A1C18), hanging plumb on the left hip from an iron chain wrapped twice around the rope, straight black staff held in the right hand topped by an ivory skull (#CBBE9C) with emissive teal-green eye sockets (#3DFFC4) and a dark matte iron handbell, three small emissive teal flame shapes attached around the body, feet wrapped in ash-grey linen strips, PBR materials, very matte wool with low specular, matte bone, fully metallic iron that reads dark because black non-metallic forge scale and fine rust cover most of it, clean game-ready asset presentation, no mud, no background props
```

## 7. Costas (vista de destaque do motivo)
*Corpo inteiro de costas: o motivo principal. A cauda do capuz desce no eixo até a primeira vértebra, a coluna cresce para baixo até o sacro sobre o painel preto, e a corda passa por baixo do painel.*

```
Full-body character concept art, back view, standing, plain light grey studio background, cool rim light outlining the hood and hem, realistic 3D render style. [DNA]. The back is the focal design: the hood tail falls down the center of the back onto a long matte black scapular panel, which carries one vertical column of fourteen ivory vertebrae growing larger downward and ending in a triangular sacrum, neatly stitched like an ossuary relic; the rope belt passes under the panel; the skirt flares into a wide clean hem with two real tears; the staff with the skull rises beside him. No cross, no cape emblem, no spikes, no gore, no zigzag hem.
```

## 8. Estudo de valor (para conferir a escala de 4 valores)
*A mesma figura em escala de cinza, com luz chapada: têm que aparecer 4 grupos de valor nítidos.*

```
Same character, front view, grayscale value study, flat lighting, four clear value groups: black scapular, charcoal habit, ash-grey hood and cape, ivory bones; only the eyes and the skull sockets glowing.
```

---

## Negative prompt (comum a todos; Stable Diffusion e Midjourney)
```
gore, blood, wounds, open flesh, rotting flesh, zombie, decayed corpse, exposed organs, maggots, screaming skull, horror face, red glowing eyes, purple magic, green fire on clothing, multiple magic colors, horns, horn-like hood tip, pointed wizard hood spike, V-shaped hood peak on the forehead, demon, devil, pentagram, inverted cross, occult sigils from real religions, Norse runes, Hebrew letters, Arabic script, legible text, armor, chainmail, plate armor, bone armor plates, templar, tabard, cross emblem on chest or cape, shepherd's crook, hooked staff, golden bell, bronze, brass, gold, brown leather belt, light brown robe, friar, Franciscan, zigzag hem, paper-cut tattered strips, jagged sawtooth edges, mud, dirt stains, moth holes, wax drips, shiny satin cloth, plastic cloth, balloon-like puffy robe, stiff cone skirt, cheerful, bright lit face, bare feet, pink skin, scythe, sword, crown, wizard hat, young man, muscular, fat, heroic pose, long beard, modern clothing, cartoon, stylized, low-poly, anime, chibi, big head, exaggerated proportions, plastic skin, extra limbs, extra fingers, deformed hands, missing staff, missing skull, missing book, missing chain, logo, watermark, signature, blurry, lowres
```

## Descritores fixos
O "DNA" visual em uma linha, para colar em qualquer prompt novo (é o `[DNA]` dos
prompts 7 e 8):

```
gaunt 50-year-old medieval Benedictine monk necromancer Brother Venâncio Cardo, Portugal 1350, realistic human anatomy about 7.5 heads, lean body, hourglass silhouette; ash-grey felted wool hood (#66635E) joined to a short round shoulder cape, the hood has a soft rounded ogive top with no spike and a long hood tail falling down his back; deep matte black face opening (#1F1E24), face in shadow with only two glowing teal eyes (#B4FFE8) and a sparse grey beard; fitted charcoal wool habit (#3A393F) with a full heavy ankle-length circle skirt, clean matte fabric, cleanly cut hem with a few real tears; a matte black scapular panel (#1F1E24) hanging front and back, the front ending in five ivory finger bones, the back carrying a single column of ivory vertebrae (#CBBE9C) ending in a sacrum; ash-grey hemp rope belt knotted at the front right; left arm with a wide hanging sleeve and a bone rosary wrapped three times around the wrist; right sleeve cut above the elbow with an ash-grey linen band, right forearm bare, blue-grey dead skin (#5B6C7E) with thin glowing teal veins and black ink-stained fingertips, holding a tall straight blackened ash-wood staff topped with an ivory human skull with glowing teal eye sockets (#3DFFC4) and a small dark iron bell (#8A8C90 darkened by forge scale) under its jaw; thick black leather book with iron corners and a glowing teal sigil hanging from the rope by an iron chain on his left hip, one thin rubric-red silk ribbon (#7A1C18); dark horn inkwell and a small old pilgrim's skull hanging from the rope knot on his right; feet wrapped in ash-grey linen strips; three small formless teal flames; palette: charcoal, matte black, ash grey, old ivory bone, one teal spectral glow, one small rubric red; no armor, no cross, no gore
```
