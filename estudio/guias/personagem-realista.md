# Guia: personagem realista com padrão AAA

Este guia é para o Designer, o Modelador, o Artista de materiais e o Revisor. Ele reúne o que estúdios AAA e artistas de personagem profissionais fazem e traduz isso para o nosso pipeline (bpy sem interface, CPU, MakeHuman e Mixamo).

> **Como foi pesquisado (dez/2026):** buscas na web sobre GDC, documentação de motores (Epic, CryEngine, Unity, Maxon), PlayStation Blog, Polycount, 80 Level e literatura de anatomia. Nesta sessão o acesso direto às páginas (WebFetch) estava bloqueado pela rede, então os números vêm dos trechos que a busca devolveu. Cada um tem a fonte indicada. Onde a fonte é fraca (fórum, blog comercial), o texto avisa. Nenhuma imagem de referência pôde ser baixada.

---

## 1. Princípios, cada um com o porquê

1. **Silhueta antes de detalhe.** Primeiro se resolve a forma em preto chapado, depois a roupa e por último o detalhe. *Por quê:* no jogo, o personagem aparece pequeno, de longe, em movimento e de vários ângulos, e o que se lê é a massa. A Riot bloqueia as formas grandes com a câmera afastada e só põe detalhe onde ele reforça a leitura principal; a Unity recomenda o teste da silhueta preta.
2. **Três escalas de forma: grande, média e pequena (cerca de 60/30/10).** A forma grande é o corpo mais o volume da roupa (capa, capuz, ombreira). A média são as peças e os cortes: cinto, gola, botas, alforje. A pequena são costuras, rebites, fivelas, rugas e arranhões. *Por quê:* se as três escalas tiverem o mesmo peso, o personagem vira "ruído". O olho precisa de áreas calmas para descansar. As fontes concordam em "uma forma dominante, mais formas de tamanhos variados"; a proporção exata é regra prática, não lei.
3. **As formas importantes ficam no alto.** No Overwatch, as formas que identificam o herói ficam na metade de cima (cabeça, ombros, arma) para serem lidas de longe, e o detalhe fino só aparece de perto. As skins não mudam a silhueta. *Por quê:* a câmera de 3ª pessoa e o inimigo distante veem a parte de cima primeiro.
4. **Valor (claro/escuro) antes de cor.** O personagem tem que ser lido em tons de cinza. No TF2, a Valve escureceu e reduziu o contraste dos pés e pôs o contraste máximo no peito e na cabeça, onde ficam a arma e o rosto. *Por quê:* a cor muda com a iluminação do cenário e o valor muda menos. Se a leitura depender da cor, a forma está fraca.
5. **O rosto é o ponto focal número 1.** É ali que ficam o maior contraste local, o detalhe mais fino e o brilho dos olhos. *Por quê:* o jogador procura os olhos e a expressão; tudo que compete com o rosto (um broche brilhante no peito, por exemplo) rouba a atenção.
6. **Anatomia real, depois a intenção.** O humano médio mede cerca de 7,5 cabeças. O "ideal" de livro tem 8 e o heroico, de 8,5 a 9. *Por quê:* exagerar sem base produz o "boneco esticado"; um personagem realista começa nas proporções reais e só exagera com motivo (herói de ação, idoso encurvado).
7. **Nenhum rosto é simétrico.** Faça uma base simétrica e depois quebre a simetria: um olho um pouco mais baixo, a mandíbula desviada, uma sobrancelha mais alta, uma cicatriz de um lado só. *Por quê:* a maioria dos rostos tem assimetria estrutural leve, e a simetria perfeita parece artificial (princípio dos animadores da Disney, citado em artigo acadêmico).
8. **Figurino em camadas, cada uma com função.** Roupa de baixo (função e conforto), roupa principal (personalidade, profissão), camada externa e acessórios (identidade, clima, status) e por fim o desgaste (a história). *Por quê:* uma roupa real tem costura, alça, fecho e um motivo para existir; sem isso, ela parece fantasia de loja. No God of War Ragnarök, o frio guiou o redesenho (pele de urso, pelagem invertida).
9. **O ambiente marca o personagem.** Lama na barra da roupa, sol desbotando os ombros, sal, fuligem, sangue seco nos punhos. A Guerrilla (Horizon Forbidden West, GDC 2022) insistiu que o ambiente tem que afetar os personagens. *Por quê:* um personagem "limpo de fábrica" não pertence ao mundo.
10. **Desgaste onde há uso, e com moderação.** Ele aparece nas bordas, nos cotovelos, nos joelhos, na barra, onde a mão segura e onde a alça roça. *Por quê:* o desgaste aleatório espalhado por tudo parece filtro "grunge"; as fontes alertam que, em excesso, fica caricato.
11. **Tecido tem espessura, peso e queda.** As dobras nascem de pontos de tensão (ombro, cotovelo, cinto, joelho) e caem pela gravidade. Tecido grosso faz poucas dobras largas; tecido fino faz muitas e pequenas. *Por quê:* uma casca lisa colada ao corpo parece tinta, não pano.
12. **Topologia serve à deformação.** Use pelo menos 3 loops de aresta em cada dobra de articulação, não ponha polos (vértices com 3 ou 5+ arestas) sobre a linha de dobra e mantenha loops concêntricos nos olhos e na boca. *Por quê:* o personagem vai ser animado; a malha bonita parada que amassa no cotovelo é malha errada.
13. **Gaste polígonos onde se vê.** Silhueta, rosto, mãos e bordas curvas levam mais polígonos; superfícies planas e áreas escondidas levam o mínimo. *Por quê:* o orçamento é finito, e o polígono numa área plana não aparece.
14. **O design precisa sobreviver à produção.** Em jogo, o conceito passa por modelagem, rig e animação. Uma capa que atravessa as pernas, uma ombreira que trava o braço e um colar rígido que entra no queixo são erros de design, não de modelagem.

---

## 2. Números de referência

### Orçamento de triângulos (LOD0, personagem inteiro com roupa)

| Contexto | Triângulos | Fonte |
|---|---|---|
| Personagem principal, PC/console (Hunt: Showdown, Crytek) | 35.000 a 70.000 | CryEngine docs, *Character Budgets* |
| Inimigo comum / chefe (Hunt) | 25.000 a 35.000 / 25.000 a 45.000 | idem |
| LOD3 do personagem principal (Hunt) | 5.000 a 8.000 | idem (via resumo do 80 Level/busca) |
| MetaHuman: corpo LOD0 → LOD3 | ~30.500 → 7.600 → 3.350 → 1.507 **vértices** | Epic, *Platform support and LOD specifications for MetaHumans* |
| MetaHuman: cabeça LOD0 | ~24.000 vértices, 713 juntas, 669 blendshapes, 8 LODs | idem |
| Nathan Drake, Uncharted 4 (PS4) | "mais que o dobro" dos polígonos do Joel do PS3 (não há número oficial) | Naughty Dog na E3 2014 (PSU, PlayStation LifeStyle) |
| Herói em jogo mobile | 15.000 a 30.000 (ponto de partida, não regra) | guia da Tripo3D (fonte comercial, confiança média) |
| Jogo mobile mais pesado / mais leve | até ~100.000 no LOD0 / 5.000 a 8.000 | mesma busca, várias fontes (confiança baixa) |
| Ossos: mobile / desktop | < 30 / 15 a 60 (doc antiga, hoje é conservador) | Unity Manual, *Modeling Optimized Characters* |
| Influências de osso por vértice | 4 (glTF, Mixamo e o padrão dos motores) | spec glTF 2.0 / nosso `gerar_saidas_rig` |
| **Nosso Venâncio Cardo (dez/2026)** | **85.082 tris, ~45 malhas, 10 materiais, 0 texturas** | `inspecionar_glb.py` |

**Leitura prática para nós:**
- **Alvo PC/console em 3ª pessoa:** de 40k a 70k triângulos no LOD0. Acima de 80k, só se o personagem for o protagonista e o pedido justificar.
- **Alvo mobile:** de 15k a 30k no LOD0.
- **Malhas e materiais:** o número de draw calls conta tanto quanto os triângulos. Cada malha × material é, em geral, um draw call. A Crytek separa os materiais por parte do corpo no herói, mas monstros usam 1 material com IDs. O Venâncio, com cerca de 45 malhas, é caro: junte as peças rígidas de mesmo material e mire em ≤ 10 malhas e ≤ 8 materiais por personagem.

### LODs
- **Corpo:** cada LOD com 1/2 a 1/4 dos vértices do anterior. O MetaHuman usa 4 LODs no corpo (30,5k → 7,6k → 3,35k → 1,5k) e até 8 na cabeça. Fonte: Epic.
- **Troca por tamanho na tela:** no Unreal, o *screen size* é a fração da tela ocupada pela esfera do modelo. Exemplo: LOD0 com ≥ 50% da tela, LOD1 abaixo disso. Fonte: Unreal docs, *Skeletal Mesh LODs*.
- **Preservação:** a redução automática exagera em algumas partes, e por isso o Unreal tem "Bones to Prioritize" (rosto e mãos). Os LODs devem manter a silhueta; a primeira coisa a cair é o detalhe interno.

### Texturas (texel density)
- 3ª pessoa: ~5,12 px/cm. 1ª pessoa e mãos/arma na câmera: ~10,24 px/cm. Fonte: Maxon (Cinema 4D docs, *Texel Density*), que traz isso como exemplo, não como padrão. Personagens AAA usam texturas de 2048² e algumas peças de 4096² (Polycount, fórum). A armadura do Hunt usa 2048², e as demais partes, 1024² (CryEngine docs).
- Na prática: um corpo de 1,75 m numa folha de 2048² dá ~5 px/cm. O rosto merece uma folha própria ou uma área grande de UV.

### Anatomia e proporção
| Medida | Valor | Fonte |
|---|---|---|
| Altura do adulto médio | ~7,5 cabeças | Wikipedia, *Body proportions* |
| Ideal clássico/Loomis / heroico | 8 cabeças / 8,5 a 9 | Wikipedia, *Aesthetic canon* (Loomis) |
| Criança de 6 a 12 anos / bebê | ~6 a 6,5 / ~4 a 5 cabeças | Fiveable, Anatomy4Sculptors (média confiança) |
| Diferença ideal × realista | está quase toda no comprimento das pernas | Wikipedia (Loomis) |
| Globo ocular adulto | ~24,2 mm (transversal), varia de 21 a 27 mm | PubMed 25431659 (TC de 250 adultos) |
| Íris | ~12 mm de diâmetro (aproximado) | patentes de detecção de olho vermelho (fonte fraca; confere com a anatomia usual de 11 a 12,5 mm) |
| Distância interpupilar | homens ~1,6 mm mais largos que mulheres; adulto em geral de 58 a 70 mm | PubMed 12090630 (a faixa é conhecimento geral, não verificado nesta busca) |

Regras de bolso de anatomia artística (conhecimento comum de desenho, sem fonte única): o meio da altura fica no púbis/quadril; a mão vai do queixo até a linha do cabelo; com o braço relaxado, o punho fica na altura da virilha; os olhos ficam no meio da cabeça. O idoso perde de 2 a 5 cm de altura, curva a coluna torácica e tem o nariz e as orelhas proporcionalmente maiores. O peso muda primeiro o pescoço, as bochechas, o abdômen e a parte interna das coxas.

### Espessura de tecido e afastamento da pele
| Material | Espessura real | No modelo (casca) | Fonte |
|---|---|---|---|
| Camisa leve / tricoline | 0,15 a 0,23 mm | 1 a 2 mm de Solidify (o real some na tela) | tabela em polegadas de site de tecidos, convertida (provável Proper Cloth; confiança média) |
| Couro bovino | 0,9 a 1,0 mm (até 2 a 4 mm em selaria/armadura) | 2 a 4 mm | ficha de produto de fornecedor (couro de 0,9 a 1,0 mm); armadura é estimativa |
| Lã grossa, casaco, hábito | 2 a 4 mm (estimativa) | 4 a 8 mm, com borda visível | **sem fonte confiável**: a busca só achou gramatura (gsm); é estimativa |

Regra prática do estúdio: o afastamento entre a camada interna e a pele vai de 3 a 8 mm em roupa justa e de 10 a 30 mm em roupa larga. Entre camadas, use ≥ 3 mm a mais que a camada de baixo. A borda (barra, gola, punho) tem que mostrar a espessura, porque é ela que vende o tecido. *Por quê:* a espessura real de tecido fino é menor que um pixel; o que o olho lê é a borda e a sombra entre as camadas.

### Topologia (Polycount, tech-artists.org, Blender Artists: fóruns)
- ≥ 3 loops atravessando cada articulação (cotovelo, joelho, dedo), e mais loops para poses extremas.
- 2 arestas "que colapsam" no lado de dentro do cotovelo/joelho toleram melhor um pivô de osso impreciso do que 1 aresta só.
- Nunca ponha um polo sobre uma linha de dobra (pálpebra, dobra do joelho).
- Ombro, axila e quadril são os pontos que mais falham; teste com o braço erguido a 90° e a 180° e com agachamento.

---

## 3. Checklists

### Designer (`design.md` / `design.json`)
- [ ] A silhueta preta de frente e de perfil identifica o personagem sem cor nem rosto. Descreva em 1 frase o que a torna única.
- [ ] Há **uma** forma grande dominante, declarada no design (ex.: "capuz pontudo + manto em A").
- [ ] As formas que identificam o personagem ficam na metade de cima.
- [ ] Altura em cabeças declarada e coerente com a idade e o tipo (7 a 7,5 realista, 8 heroico; justifique se for fora disso).
- [ ] O rosto tem ≥ 3 assimetrias declaradas, com o lado (ex.: "pálpebra esquerda mais caída", "nariz desviado para a direita").
- [ ] Figurino em camadas: tabela com camada, peça, material, espessura, função e por que o personagem usa a peça.
- [ ] Cada peça tem fecho ou suporte plausível (amarra, botão, fivela, alça, costura).
- [ ] Mapa de desgaste: onde, por quê (ação, clima, idade) e quanto (0 a 3).
- [ ] Paleta com valores: 1 cor dominante (60%), 1 secundária (30%) e 1 de destaque (≤ 10%, perto do rosto ou do ponto focal). Teste em cinza: o rosto e o ponto focal têm o maior contraste.
- [ ] Nenhuma peça impede o movimento (braço erguido, sentar, correr). As peças que balançam (livro na corda, capa, rabo de cavalo) estão marcadas como "secundárias" para o rig.
- [ ] Plataforma-alvo e orçamento (PC/console ou mobile) declarados no `design.json`.

### Modelador (`modelo.py`)
- [ ] Os triângulos totais estão dentro do orçamento declarado (rode `inspecionar_glb.py`).
- [ ] ≤ 10 malhas e ≤ 8 materiais. As peças rígidas de mesmo material e osso estão unidas.
- [ ] Proporções conferidas: altura em cabeças medida no `tpose.png` (até ±0,25 cabeça do design).
- [ ] As assimetrias do design aplicadas com os alvos `asym/*` e `l-`/`r-` do MakeHuman, com valores diferentes de cada lado.
- [ ] Os olhos refletem a luz: a córnea é uma calota separada e brilhante (roughness ≤ 0,05) sobre a íris, e o `preview.png` mostra um ponto de brilho em cada olho.
- [ ] Cascas com espessura (Solidify) e bordas visíveis; o afastamento segue a tabela da seção 2; nenhuma camada atravessa a outra no `rig_teste.png`.
- [ ] A pele coberta foi apagada (`ocultar_pele`) em toda a região sob roupa.
- [ ] Dobras: pelo menos as de tensão (cotovelo, ombro, cintura/cinto, joelho) e as de queda (barra, manga) aparecem na geometria ou no normal map.
- [ ] No `rig_teste.png`, o cotovelo e o joelho mantêm o volume (sem "canudo dobrado"), o ombro não afunda e a roupa não estoura.
- [ ] As peças que balançam têm osso extra (ex.: `livro_corda_01..03`), filho do osso que as carrega, para os spring bones do motor.
- [ ] LODs exportados quando a plataforma pede: `_LOD0`, `_LOD1` (~50%) e `_LOD2` (~25%), sem mudar a silhueta.

### Revisor (`revisao.md`)
- [ ] `silhueta.png`: dá para reconhecer o personagem a 64 px de altura? (Reduza a imagem e confira.)
- [ ] `preview.png` em cinza (dessaturado): o maior contraste está no rosto ou no ponto focal declarado? Os pés estão mais calmos que o peito?
- [ ] As três escalas existem? Há áreas de descanso? O detalhe pequeno está espalhado por igual (= ruído)?
- [ ] O rosto não está simétrico: compare-o com a imagem espelhada.
- [ ] Os olhos têm brilho e umidade (ponto especular); não estão "foscos de boneco".
- [ ] Toda peça tem espessura nas bordas e fecho plausível.
- [ ] O desgaste está nos lugares de uso e bate com o roteiro (profissão, clima, idade); nada novo de fábrica sem justificativa.
- [ ] `rig_teste.png`: não há atravessamentos, perda de volume nem pele aparecendo.
- [ ] Os números batem com o orçamento (triângulos, malhas, materiais, ossos, ≤ 4 influências).
- [ ] Cada falha registrada traz arquivo, item e responsável (Designer, Modelador, Materiais ou Props).

---

## 4. Erros de amador (e a correção)

| Erro | Correção |
|---|---|
| Detalhe pequeno antes de a forma grande estar certa (poros num corpo de proporção errada) | Feche a silhueta e as proporções primeiro; só depois a escala média e então a pequena. |
| Rosto perfeitamente simétrico | Base simétrica, depois ≥ 3 assimetrias leves (1 a 3 mm) e rugas assimétricas. |
| Olho fosco, sem córnea, sem umidade | Calota de córnea brilhante, sombra da pálpebra sobre o globo e linha úmida (tearline) na pálpebra inferior. |
| Roupa como "tinta" colada no corpo | Afastamento de 3 a 30 mm conforme o tecido, espessura nas bordas, dobras de tensão e de queda. |
| Todas as peças com o mesmo nível de detalhe (ruído) | Regra 60/30/10: detalhe concentrado no ponto focal e áreas calmas no resto. |
| Desgaste uniforme, "grunge" em tudo | Desgaste só em bordas, pontos de contato e barras, com intensidade de 0 a 3 justificada pela história. |
| Cores saturadas no corpo inteiro / contraste igual em tudo | Teste em cinza; o contraste máximo vai no rosto e no ponto focal e os pés ficam mais escuros e calmos. |
| Proporção "de boneco": cabeça grande demais, pernas curtas | Medir em cabeças: 7 a 7,5 realista; a diferença para o heroico está nas pernas. |
| Polígonos gastos em superfícies planas e silhueta serrilhada | Densidade na silhueta, no rosto e nas mãos; reduza os planos. |
| 40+ malhas soltas e 1 material por peça | Junte as peças por material e osso; use atlas de textura. |
| Topologia que amassa no cotovelo/joelho e ombro que afunda | 3+ loops na dobra, sem polos na dobra; teste com pose extrema. |
| Objeto pendurado preso rígido (livro na corda que não balança) | Cadeia de 2 ou 3 ossos extras com pesos 100% por segmento; a física fica no motor (spring bone). |
| Camadas que se atravessam na animação | Ordem de dentro para fora, afastamento crescente, pele oculta sob roupa, conferência no `rig_teste`. |
| Personagem "limpo de fábrica" num mundo sujo | Marcas do ambiente: barra suja, ombros desbotados, poeira nas dobras de baixo. |
| Arma ou prop desenhado à parte, sem relação com o personagem | O prop é extensão do personagem: mesmo desgaste, mesma paleta e a mesma história. |

---

## 5. O que dá para fazer no nosso pipeline

Somos scripts bpy, sem interface, em CPU, sem escultura à mão, sem Substance, sem Marvelous e sem motor de jogo para conferir. Nem tudo que é AAA cabe aqui.

### Viável já (faça sempre)
- **Proporção, idade e peso** pelas macros do MakeHuman, e **altura em cabeças** medida no render.
- **Assimetria facial:** existem 62 alvos em `targets/asym/` (sobrancelha, bochecha, orelha, olho 1 a 8, mandíbula, boca, nariz, têmpora) e centenas de alvos `l-`/`r-` em `eyes/`, `ears/` e outras pastas. Use valores diferentes de cada lado.
- **Silhueta e valor:** `silhueta.png` já sai. Basta acrescentar um render dessaturado (Cycles, CPU) e um reduzido a 64 px para o Revisor.
- **Camadas e espessura:** `casca(...)` com `espessura` (Solidify) e afastamento por camada; `vestir(...)` para peças modeladas à parte.
- **Orçamento:** `inspecionar_glb.py` já conta triângulos e materiais. É possível unir as malhas por material antes do export (`bpy.ops.object.join`, com os pesos preservados).
- **LODs:** modificador Decimate (collapse) aplicado em cópias, exportadas com os sufixos `_LOD0`/`_LOD1`/`_LOD2` no FBX (a Unity monta o LODGroup sozinha com esses sufixos). No glTF não há LOD padrão; o Godot 4 gera LODs de malha automaticamente na importação.
- **Ossos secundários** para o que balança (livro na corda, capa, bolsa, trança): é só uma cadeia de ossos filha do osso portador, com pesos por segmento. A física fica no motor (spring bone no Godot; no Unity, um pacote de dynamic bone ou cloth).

### Aproximação (dá, mas não fica igual ao AAA)
- **Dobras de tecido:** o AAA usa simulação (Marvelous) e escultura com bake. Aqui temos três caminhos: (a) a simulação de tecido do próprio Blender em CPU, numa pose estática, antes de riggar (lento, e a malha simulada precisa de limpeza); (b) dobras procedurais por Displace com textura ao longo de linhas de tensão; (c) normal map assado em Cycles CPU de uma cópia com Displace/Multires para a malha baixa. A opção (c) é a mais "AAA" e a mais lenta.
- **Rugas e poros:** os alvos do MakeHuman dão a forma grande; a ruga fina só aparece no normal map ou bump procedural (Materiais). Não há escultura à mão, então as rugas são genéricas, não "da vida desse personagem".
- **Olhos:** dá para adicionar a calota de córnea, a tearline (um anel fino brilhante na pálpebra inferior) e a malha de oclusão (sombra da pálpebra), como nos olhos AAA (CryEngine, Character Creator). Mas a refração real depende do shader do motor, e no glTF ela é limitada.
- **Desgaste e sujeira:** máscaras procedurais por curvatura e oclusão (Pointiness e AO no Cycles), assadas na textura. Funciona; fica menos intencional que a pintura à mão.
- **Topologia:** a malha do MakeHuman já tem loops razoáveis para deformar. As roupas feitas por casca herdam essa topologia; as peças feitas com primitivas muitas vezes não têm loops nas dobras, e o Modelador precisa subdividir onde dobra.
- **Expressões faciais:** em `targets/expression/units/` há unidades de expressão que podem virar shape keys. É pouco perto das 669 blendshapes do MetaHuman, mas já permite piscar, sorrir e franzir.

### Não viável aqui (seja honesto com o usuário)
- Escultura de alta frequência à mão (ZBrush), escaneamento 3D e texturas de fotogrametria.
- Cabelo em fios (groom) e hair cards com qualidade AAA. Fazemos cascas e tufos com primitivas; fica estilizado.
- Rig facial FACS completo (centenas de juntas e correctives), músculos e pele deslizante.
- Física de tecido em tempo real e conferência dentro do motor: isso é do Godot/Unity, não do nosso export.
- Retopologia artística manual peça por peça e pintura de textura por um artista (Substance Painter).
- Iluminação de jogo e shaders específicos (SSS de pele, cabelo anisotrópico) idênticos ao motor; o render do Cycles é só uma aproximação.

---

## 6. Exemplos de jogos: o que aprender (princípios, não designs)

- **The Last of Us Part II / Uncharted 4 (Naughty Dog):** o realismo vem do rosto e da animação facial, mais do que de polígonos. No Uncharted 4, o salto foi de 120 para 850 animações faciais possíveis. Lição: o orçamento vai para o rosto e os olhos.
- **Horizon Forbidden West (Guerrilla):** 168 cabeças de alta qualidade em 3 anos, com um pipeline repetível; o ambiente precisa marcar o personagem. Lição: processo padronizado e personagem adaptado ao bioma.
- **God of War Ragnarök (Santa Monica):** o clima e a história mudam o figurino. A pele do animal e a roupa de frio dizem onde o personagem está e o que passou. Lição: cada camada tem motivo.
- **The Witcher 3 (CD Projekt Red):** a armadura com peças, alças, camadas e mangas soltas mostra "como se veste de verdade" e vende a autenticidade do mundo. Lição: fecho, alça e camada valem mais que ornamento.
- **Red Dead Redemption 2 (Rockstar):** roupas de época, combinação de peças por camada e roupa que se suja e funciona com o clima. Lição: o figurino tem lógica funcional e temporal.
- **Hunt: Showdown (Crytek):** personagens de 35k a 70k triângulos, cuja contagem sobe com o equipamento. Lição: um orçamento explícito, que escala com a quantidade de equipamento.
- **Team Fortress 2 (Valve):** gradiente de valor (pés escuros e calmos, peito e cabeça com contraste), com a silhueta e a proporção legíveis sem sombreamento. Lição: projete a leitura em cinza.
- **Overwatch (Blizzard):** as formas que importam ficam no alto, a silhueta não muda entre skins e a legibilidade é a base. Lição: a identidade mora na silhueta.
- **Dark Souls / Elden Ring (FromSoftware):** silhuetas fortes com capa, elmo e arma, e um figurino gasto que conta a história do mundo sem texto (observação geral, não fonte de estúdio). Lição: o desgaste também é narrativa.

---

## 7. Fontes

Orçamento, LODs e texturas
- CryEngine 5, *Character Budgets* (Hunt: Showdown): https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756816/pages/23307976
- Epic, *Platform support and LOD specifications for MetaHumans*: https://dev.epicgames.com/documentation/en-us/metahuman/platform-support-and-lod-specifications-for-metahumans
- Epic, *Skeletal Mesh LODs in Unreal Engine*: https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-lods-in-unreal-engine
- Unity Manual, *Modeling Optimized Characters*: https://docs.unity3d.com/2018.4/Documentation/Manual/ModelingOptimizedCharacters.html
- Tripo3D, *Polycount guide* (comercial): https://www.tripo3d.ai/tutorials/polycount-guide
- Maxon, *Texel Density*: https://help.maxon.net/c4d/en-us/Content/html/Texel_Density.html
- Polycount, *Polycounts in next-gen games thread*: https://polycount.com/discussion/141061/polycounts-in-next-gen-games-thread
- Game Informer, tecnologia do Uncharted 4 (850 animações faciais): https://gameinformer.com/b/features/archive/2015/01/23/how-uncharted-4-is-taking-game-technology-to-the-next-level
- PSU, Uncharted 4 Drake com o dobro de polígonos do Joel: https://www.psu.com/news/e3-2014-uncharted-4-runs-at-1080p-nathan-drake-features-double-the-polygons-of-joel/

Forma, silhueta e leitura
- Valve, *Illustrative Rendering in Team Fortress 2* (NPAR 2007): https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf
- Valve, *Stylization with a Purpose* (GDC 2008): https://cdn.fastly.steamstatic.com/apps/valve/2008/GDC2008_StylizationWithAPurpose_TF2.pdf
- GDC 2017, Petras & Tsang, arte do Overwatch: https://gdcvault.com/play/1024268/
- PC Gamer, *How Torbjörn became the art inspiration for all of Overwatch*: https://www.pcgamer.com/how-torbjrn-became-the-art-inspiration-for-all-of-overwatch
- 80 Level, *Character Design: Shape Language and Readability*: https://80.lv/articles/character-design-shape-language-and-readability/
- Unity Blog, *Design recognizable video game characters*: https://unity.com/blog/design-recognizable-video-game-characters

Figurino e narrativa
- PlayStation Blog, figurino de Kratos e Atreus em Ragnarök: https://blog.playstation.com/2022/10/20/from-concept-art-to-cosplay-creating-kratos-and-atreus-new-looks-for-god-of-war-ragnarok/
- Game Developer, GDC 2022, rostos de Horizon Forbidden West: https://www.gamedeveloper.com/marketing/creating-and-integrating-the-many-faces-of-horizon-forbidden-west
- Guerrilla, *Creating the many faces of Horizon Forbidden West*: https://www.guerrilla-games.com/read/creating-the-many-faces-of-horizon-forbidden-west
- GDC Vault, *Repopulating the Earth: Character Production on Horizon Zero Dawn*: https://gdcvault.com/play/1024992/Repopulating-the-Earth-Character-Production
- PC Gamer, *The Witcher 3 has the best armor in video games*: https://www.pcgamer.com/the-witcher-3-has-the-best-armor-in-video-games
- Creative Bloq, *15 pro character design tips*: https://creativebloq.com/3d/15-pro-character-design-tips-61412006

Anatomia, rosto e olhos
- Wikipedia, *Body proportions*: https://en.wikipedia.org/wiki/Body_proportions
- Wikipedia, *Aesthetic canon* (Loomis): https://en.wikipedia.org/wiki/Aesthetic_canon
- PubMed, diâmetro do globo ocular em adultos: https://pubmed.ncbi.nlm.nih.gov/25431659/
- PubMed, distância interpupilar por idade e sexo: https://pubmed.ncbi.nlm.nih.gov/12090630/
- CryEngine, *Eye Shader*: https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/15728675
- Reallusion, *HD Eyes*: https://www.reallusion.com/Character-Creator/hd-eyes-eyelashes.html
- 80 Level, *Making a realistic CG eye*: https://80.lv/articles/making-a-realistic-cg-eye-in-maya-and-v-ray

Topologia e tecido
- tech-artists.org, *Edgeflow for good deformation*: https://www.tech-artists.org/t/edgeflow-for-good-deformation/895
- Polycount, *Thickness for clothing in game-ready models*: https://polycount.com/discussion/238040/thickness-for-clothing-in-game-ready-models
- Polycount, *Marvelous Designer into game asset workflow*: https://polycount.com/discussion/201085/marvelous-designer-into-game-asset-workflow-question
- 80 Level, *Scavenger: clothes production and retopology*: https://80.lv/articles/scavenger-clothes-production-and-retopology-in-maya
- Proper Cloth, *Fabric thickness & weight*: https://propercloth.com/reference/fabric-thickness-weight/

- MAGES, *Common mistakes in 3D character design*: https://mages.edu.sg/blog/common-mistakes-in-3d-character-design-how-to-avoid-them/
- Creative Bloq, *18 tips for game character models* (erros comuns): https://www.creativebloq.com/how-create-character-models-games-18-top-tips-9113050
