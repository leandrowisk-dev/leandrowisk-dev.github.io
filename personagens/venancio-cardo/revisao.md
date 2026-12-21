# Venâncio Cardo — Revisão

## Rodada 3 — 2026-12-21

O número segue o `status.json` (rodada 3). Não há `revisao.md` das rodadas
anteriores: a 1 foi interrompida pela troca para humano realista e a 2 foi
rejeitada pelo usuário ("não tá parecendo um necromante") antes da revisão.
Esta é a primeira revisão gravada.

**Veredito:** CORREÇÕES NECESSÁRIAS. O modelo passa e não precisa ser regerado.
A única correção que bloqueia é de documentação no design.

### Inspeção do modelo
`python3 estudio/inspecionar_glb.py personagens/venancio-cardo`:
- **Altura do corpo:** 1,72 m, igual ao alvo de 1,72 m.
- **Caixa:** 1,72 × 2,017 m (largura × profundidade, T-pose com o cajado).
- **Triângulos:** 85 082 de um limite de 100 000.
- **Malhas:** 44. Todas as 45 peças do `design.json` existem, porque `olhos` é um
  material do `corpo`.
- **Rig:** 52 ossos, no máximo 4 influências por vértice e 0 vértices sem peso.
- **Materiais:** os 10 da paleta, com os hex idênticos aos do `design.json` e
  nenhum material extra.
- **Emissão no .glb:** `espectral` tem força 5 e `olhos` tem força **16**. O
  `design.json` pede 6 (ver correção 1).
- **Arquivos:** `.glb` com 2,8 MB e `.fbx` com 4,6 MB.
- **`problemas`:** `[]`.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido: necromante medieval, sombrio, 12+, humano realista riggado | ✅ | O tom é melancólico e ameaçador. Os ossos são limpos e não há carne nem ferida. O `pedido.md` ainda diz "estilizado low-poly" no briefing (ver observações). |
| **Leitura de gênero (`silhueta.png`)** | ✅ | Só pela sombra se lê necromante: capuz em ponta, ombros serrilhados, cajado mais alto que ele com um crânio redondo e o sino no topo, barra em tiras, braço que chama com dedos em garra e almas soltas no ar. Quatro dos cinco sinais do `teste_silhueta` aparecem nítidos e o quinto, o braço, também lê. |
| **Leitura de gênero (`preview.png`)** | ✅ | Bate com os motivos de `referencias.md`: capuz fundo com olho aceso, uma única cor espectral saturada sobre roupa quase preta, cajado com crânio de órbitas acesas, estola de ossos, grimório acorrentado com runa, mão necrosada com veias acesas, farrapos e almas. Não sobrou nada de frade ou pastor: não há gancho, bronze nem couro marrom. |
| Roteiro: dados básicos consistentes | ⚠️ | O crânio do cinto é "de um irmão sem nome, o primeiro que a peste levou", mas a história diz que ele anotou o nome de cada um dos 41 (ver observações). A nota ao Diretor sobre o crânio "virar anônimo" ficou redundante, porque ele já é anônimo. |
| Roteiro: motivação, medo e conflito | ✅ | O livro, o abade e Tomé amarram a motivação, o medo e o preço (a mão). |
| Roteiro → Design: as 8 âncoras | ✅ | As 8 estão na tabela de âncoras com a solução e o motivo de referência. |
| Época, ofício e clima → roupas | ✅ | Hábito beneditino podre, mozeta do abade, cinto de corda, ferro no lugar do bronze, runa latina e panos de mortalha nos pés. |
| Paleta e silhueta ↔ personalidade | ✅ | Uma cor de poder, um acento quente na rubrica e um triângulo escuro com o topo em ponta. |
| design.md ↔ design.json: paleta, peças e altura | ✅ | São 10 cores com os mesmos hex, 45 peças e 1,72 m nos dois. Toda peça usa uma chave da paleta. |
| **design.md ↔ design.json ↔ modelo: pose, emissão e livro** | ❌ | A `pose_apresentacao` tem valores novos (Head -34, LeftArm [32,0,18], RightArm [-10,50,75], RightForeArm [100,0,0], RightHand [0,28,0]). A primeira metade de `pose_notas`, a âncora 7 e o histórico do `design.md` ainda descrevem a pose antiga (Head -16, LeftArm [60,0,-22], RightArm [0,0,58], RightForeArm [70,0,0]). A emissão de `olhos` é 6 no design e 16 no modelo. O livro mede 28 × 38 × 12 cm no design e 20,4 × 27,7 × 8,8 cm no modelo, girado +72° em Z. |
| Design → prompts | ✅ | Os 10 hex e nomes estão corretos. O cajado está na mão direita e o livro no quadril esquerdo. O crânio do cinto é anônimo e fica à direita. São 5 almas sem rosto, e o negative prompt cobre gore, gancho e bronze. Nenhum prompt contradiz o roteiro. |
| Inspetor sem problemas | ✅ | `problemas: []`. |
| Rig: a pose de descanso é T-pose (`tpose.png`) | ✅ | Os braços ficam na horizontal e as pernas retas. O cajado, o rosário e a alma da mão seguem os ossos da mão, como o prompt 6 prevê. |
| Rig: `rig_teste.png` | ✅ | A pele não atravessa a roupa: a canela levantada mostra as `meias` e não a pele. Nenhum acessório se solta: o cajado fica na mão direita, o rosário e a alma no punho esquerdo, e o livro, a corrente, o crânio pequeno e a corda no quadril. Não há articulação quebrada, e a mozeta e as mangas acompanham os braços. Com as cores consertadas, os ossos, a runa e a fita aparecem certos. Pontos menores estão nas observações. |
| `.fbx` existe | ✅ | `venancio-cardo.fbx`. |
| Peças obrigatórias no modelo e visíveis | ✅ / ⚠️ | As 45 estão no .glb. No preview se veem o capuz, o forro, o olho, a mozeta, a estola com os ossos e as pontas, a corda, o crânio pequeno, o rosário, a necrose, as veias, as pontas pretas, as manchas da esquerda, o livro com a runa, as luzes, a fita e a corrente, o cajado com as amarras, o crânio, as órbitas e a campainha, e 4 a 5 almas. O `tinteiro_chifre` e o `tinteiro_luz` ficam atrás do quadril direito e não aparecem no preview, por decisão do próprio design ("lado direito e de trás"). |
| Lados (assimetria) | ✅ | O cajado está na mão direita (-X), com a manga direita rasgada e o antebraço necrosado. O livro e a corrente ficam no quadril esquerdo (+X). O crânio pequeno e o tinteiro ficam à direita. O braço que chama é o esquerdo, a mão viva. |
| Elemento marcante na silhueta | ✅ | O crânio do abade fica por fora e bem acima do capuz (topo a ~2,01 m na pose), com a campainha pendurada. |
| Proporções | ✅ | Anatomia de ~7,5 cabeças e 1,72 m. A largura dos ombros vem da mozeta. |
| Defeitos visíveis | ⚠️ | Não há peças fora da câmera nem assimetria acidental. Os pontos menores estão nas observações: pés, cordão do crânio pequeno e cajado no rig_teste. |
| Limite 12+ | ✅ | Os crânios e ossos são limpos e cor de marfim, sem carne, sangue nem expressão de horror. As almas são chamas sem rosto. A runa usa só cruz e letras latinas. |
| `modelo.md`: uso em Godot, Unity, Mixamo e web | ✅ | Os quatro estão lá, com retarget/BoneMap no Godot, Humanoid no Unity, upload do FBX com o rig existente no Mixamo e `GLTFLoader` + `AnimationMixer` + bloom na web. |

### Avaliação das dúvidas do Modelador (`modelo.md`)
1. **Medidas do livro:** aceitar as medidas do modelo, 0,204 × 0,088 × 0,277 m e
   rotação de +72° em Z. O livro continua grande e escuro, lê bem no preview e
   encosta na coxa sem atravessar a saia. O sinal +Z para a capa olhar para a
   frente e a esquerda está certo pela convenção (+X = esquerda).
2. **Emissão dos olhos 16:** aceitar. Com 6 o olho sumia na sombra do capuz. Com
   16 ele é o ponto mais aceso do rosto e não estoura no render, e isso cumpre a
   regra do próprio design ("não diminua a emissão").
3. **Nova pose:** aceitar. Com Head -34 o rosto ainda fica ~6° à frente no total
   (22 + 18 − 34) e olha por baixo da aba. Com LeftArm [32,0,18] o braço que chama
   aparece na silhueta de frente. Com o braço direito novo a haste fica vertical e
   a mão fecha nela. Pela regra do Modelador ("não edite roteiro nem design"),
   porém, a pose foi gravada no `design.json` por quem não é dono dele. O Designer
   precisa assumir essas mudanças (correção 1).

### Correções
1. **[Designer]** O design não descreve mais o modelo entregue em três pontos, e o
   `pose_notas` se contradiz: a primeira metade traz os valores antigos e o fim
   traz "AJUSTES DO MODELADOR" com os novos. → Ratifique as três decisões no
   `design.json` e no `design.md`. Não é preciso regerar o modelo, porque o
   `modelo.py` já lê a pose do `design.json` e usa a emissão 16.
   - **Pose:** reescreva `pose_notas` de uma vez só com os valores atuais (Head
     -34, LeftArm [32,0,18], RightArm [-10,50,75], RightForeArm [100,0,0],
     RightHand [0,28,0]). Não pode sobrar nenhuma menção a Head -16/-20,
     LeftArm [60,0,-22], "abaixado 58°" ou "cotovelo 70°". No `design.md`,
     atualize a solução da âncora 7 e acrescente uma linha ao histórico.
   - **Emissão dos olhos:** `materiais.olhos.emissao` = 16.0 no `design.json`. No
     `design.md`, troque "(emissivo, 6,0)" e "`olhos` = 6,0" por 16.
   - **Livro:** dimensões de 20 × 28 × 9 cm (largura × altura × espessura) e capa
     girada +72° em Z, na peça `livro_capa` do `design.json` e nas duas menções a
     "28 × 38 × 12 cm" do `design.md` (tabela de peças e âncora 5).
   - Arquivos: `design.json`, `design.md`.

### Observações menores (não bloqueiam)
- **[Modelador] Pés:** os `pes_panos` seguem a forma dos dedos e, no preview e no
  rig_teste, leem como pés descalços cinzentos. As faixas em espiral de 2,5 mm
  quase não aparecem. Isso contraria o "bare feet" do negative prompt e o espírito
  da âncora 6. Sugestão: alisar a casca sobre os dedos (sem relevo das unhas e
  dos vãos) ou engrossar as faixas para 5 mm ou mais.
- **[Modelador] Cordão do crânio pequeno:** sai do cinto quase na horizontal,
  como uma vareta rígida, e o crânio fica a ~6 cm da saia, à direita. Sugestão:
  fazer o cordão cair na vertical, com o crânio encostado na lateral do quadril e
  ainda fora do caminho da coxa.
- **[Modelador] `modelo.md`:** diz que o render entregue é o #7, mas o atual é o
  #8, regerado pelo Diretor depois da correção das cores. Atualize a referência.
- **[Modelador] rig_teste:** na pose exagerada, a haste do cajado passa por trás
  do capuz e a ponta encosta na manga esquerda. A causa é o comprimento do cajado
  (~1,9 m) preso à mão direita, não um erro de pesos. Vale registrar no
  `modelo.md` que animações com o braço direito acima da cabeça vão pedir ajuste
  do punho.
- **[Designer] Tinteiro:** é `obrigatoria`, mas fica atrás do quadril direito e
  não aparece no preview. Se ele importa para a leitura, ponha-o mais à lateral;
  se não importa, marque `obrigatoria: false`. O `cinto_corda` está como
  `prender` em Hips no design, mas o modelo usa `vestir` com os pesos da saia.
  Vale alinhar a técnica no `design.json`.
- **[Roteirista]** "Um irmão sem nome, o primeiro que a peste levou" não fecha com
  "anotou cada nome no necrológio". Sugestão: "um crânio sem nome, de uma cova
  comum que a peste deixou sem marca". Remova também a nota redundante ao
  Diretor sobre torná-lo anônimo.
- **[Diretor] `pedido.md`:** o briefing ainda diz "Estilo visual alvo: 3D
  estilizado low-poly", embora o log registre a troca para humano realista e
  riggado. Atualize o briefing.
- **Pose:** com Head -34 o "queixo baixo" do roteiro ficou mais neutro, e a
  ameaça vem da aba e do olho aceso. Isso é questão de gosto e funciona no
  preview.
