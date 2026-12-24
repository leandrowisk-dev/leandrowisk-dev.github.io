# Lacaio do Ermo: revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORRIGIR. São três itens obrigatórios, todos pequenos. Forma, metal, animações e arquivos estão aprovados: não é
preciso refazer nenhuma animação nem repintar nada.

### Como foi conferido
Os arquivos finais foram abertos de novo, sem usar os relatórios: `bpy` (os dois `.glb` e os três `.fbx`), Cycles e three.js com
sombra e ambiente. Frente, costas, lados, 52° de cima, oito quadros de cada ação na cheia, doze quadros ao todo na leve, e closes
da lâmina. Godot e Unity não foram testados.

### Inspeção do modelo
| | Cheia | Leve | `_mixamo.fbx` |
|---|---|---|---|
| Triângulos (teto) | 11 884 (12 000) | 3 968 (4 000) | 11 884 |
| Altura; escala do esqueleto | 1,619 m; 1,0 | 1,617 m; 1,0 | 1,619 m; 1,0 |
| Ossos; influências por vértice | 58; 3 | 58; 3 | 52, só os padrão |
| Malhas; materiais; atlas | 1; 1; 1024 | 1; 1; 512 | 1; 1; 1024 |
| Texturas embutidas | `.glb` 4, `.fbx` 5 | `.glb` 4, `.fbx` 5 | 5 |
| Ações | 7 no `.glb` e no `.fbx`, mesmos nomes e duração | iguais às da cheia | nenhuma, como documentado |
| Problemas do inspetor | nenhum | nenhum | não se aplica |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e mudança para vilão | ✅ | o roteiro está coerente: serve ao vilão e abre caminho até a vila. Sobraram três frases antigas (sugestão 4) |
| Âncoras do roteiro → design → modelo | ✅ | as seis existem e se veem: capa, risco, roçadoura, linho, conserto no antebraço, postura |
| Leitura a 52°, pequeno, piso escuro | ✅ | disco claro, risco verde-água e pernas com vão, nas duas versões, parado, andando e atacando |
| Distinto do Venâncio e de esqueleto comum | ✅ | ele é saia e capuz com cajado vertical; o lacaio é disco com crânio à mostra e arma baixa |
| Costas | ✅ | capa inteira, coluna e bacia limpas, sem peça solta |
| Lâmina | ✅ | lê como metal: o reflexo muda com o ângulo e com o movimento, e o fio acende. Na sombra ela escurece, como metal real |
| Animações | ✅ | laços fecham em 0,00 mm; `attack`, `hit` e `spawn` acabam exatamente no parado; pé no apoio a 0,78 e 2,40 m/s, como na tabela; nada entra no chão nas caminhadas |
| Peça flutuando | ❌ | patela da cheia (correção 1) |
| Documentos entre si | ❌ | `modelo.md` contradiz `animacao.md` (correção 2) |
| Imagens batem com o arquivo | ❌ | quatro imagens antigas (correção 3). `preview.png`, `rig_teste.png` e os dez GIFs já estão com a lâmina nova |
| Licenças | ✅ | tudo gerado pelo estúdio, CC0, registrado |
| Caminhos de máquina, nomes de pessoa ou de outro projeto | ✅ | nenhum. Os `.fbx` guardam só o nome `lacaio_final.blend`, sem pasta |

### Correções obrigatórias
1. **[Modelador] A patela da versão cheia flutua à frente do joelho.** Encosta só em T-pose (0,3 mm). Com o joelho dobrado, o vão é de
   7,8 mm no parado, até 11,9 no `walk-loop` e no `attack`, e até 13,6 no `run-loop`; o limite do design é 1,5. De lado, no painel 3D,
   vê-se um disco solto no ar. A tabela "Vão de junta" do `animacao.md` não incluiu a patela.
   → Recuar as duas patelas **10 mm** para trás (+Y) no descanso, sem mudar peso, UV nem animação. Testei: o vão cai para 0 no parado
   e no máximo 4,2 no `run-loop`; ela entra até 4,2 no fêmur, do lado escondido. Não divida o peso com a coxa: na `death` os dois
   ossos se separam. Aplicar em `lacaio-do-ermo.glb`, `.fbx`, `_mixamo.fbx` e em `modelo.py`/`ossos.py`. A leve não tem o defeito.
   *Importa: médio. Não se nota na câmera do jogo; nota-se ao girar o modelo de perto.*
2. **[Modelador] `modelo.md`, seção "Uso", manda fazer o que quebra a morte e o nascer.** Diz Unity em *Humanoid*, Godot com *BoneMap*
   e enviar o `.fbx` de 58 ossos ao Mixamo. O `animacao.md` diz o contrário, e está certo.
   → Unity: *Rig = Generic*. Godot: usar o `.glb` sem redirecionar. Mixamo: enviar `lacaio-do-ermo_mixamo.fbx`. Ou trocar a seção
   por um link para "Tocar", do `animacao.md`.
   *Importa: alto. Quem seguir o texto perde a queda dos ossos na `death` e no `spawn`.*
3. **[Materiais] Quatro imagens não mostram o arquivo entregue.** `tpose.png` é da fase de modelagem: sem textura e com o risco
   ciano, e aparece no painel. `materiais.png`, `com_o_dono.png` e `leitura_topo.png` têm a lâmina antiga, a que o usuário achou opaca.
   → Refazer as quatro a partir do `.glb` final, depois da correção 1.
   *Importa: médio. É só imagem, mas é por ela que o usuário julga o metal.*

### Sugestões (não bloqueiam)
1. **[Materiais] Sombra na capa da leve, em three.js.** Um pedaço do avesso da camada de baixo passa ~3 mm à frente da face de fora.
   Com sombra ligada e os valores padrão, a faixa logo abaixo da camada de cima fica quase preta de perto. `light.shadow.bias = -0.002`
   resolve na maior parte; vale uma linha no `materiais.md`. Com dupla face ligada, a mesma faixa aparece marrom e lisa.
2. **[Animador] `death` 20–26:** a roçadoura assenta plana no 18, levanta a lâmina uns 15 cm, fica assim até o 24 e deita de novo no
   28. Lê como quique, mas meio parado no ar. Metade da altura bastaria.
3. **[Materiais] `materiais.md`:** a tabela de tamanhos é de antes das animações (`.glb` 2316 KB; hoje são 3016 KB na cheia e 1453 KB
   na leve). O `design.json` ainda dá rugosidade 0,55 ao ferro, que hoje é de 0,30 a 0,40 no corpo.
4. **[Roteirista e Designer] Palavras de quando ele era aliado:** "mostra que é aliado" (âncora 2 do roteiro), "não é inimigo"
   (conceito do design) e "Aliado, não inimigo" (pedido). Trocar por "é do Venâncio", porque para a vila ele é o inimigo.

### Já conhecidos, não pioraram
Contorno poligonal da capa nos ombros; facetas nos dedos e no crânio da leve de perto; crânio cruzando a gola na `death` e a capa no
`spawn`, rápidos e invisíveis na câmera do jogo. O vão de 2,8 mm no punho da leve não foi medido de novo; nas imagens não se nota.

### Para fechar a rodada 2
Medir o vão da patela (até ~4 mm nas cinco ações em pé), rodar o inspetor nas duas versões e olhar as quatro imagens novas.

## Rodada 2 — 2026-12-23

**Veredito:** APROVADO. As três correções obrigatórias da rodada 1 estão resolvidas. Esta rodada conferiu só elas e a `ficha.md`.

| Correção da rodada 1 | Status | O que foi conferido |
|---|---|---|
| 1. Patela da cheia | ✅ | Nos três arquivos, só os vértices das duas patelas mudaram, exatamente 10 mm em +Y. Faces, UV, pesos, esqueleto, texturas e as 7 ações são idênticos aos de antes (o `_mixamo` segue sem ações). Vão medido em todos os quadros, igual no `.glb` e no `.fbx`: 0 no parado, 4,2 mm no pior quadro do `run-loop` (antes, 7,8 e 13,6) |
| 2. `modelo.md`, "Uso" | ✅ | Unity em *Generic*, Godot com o `.glb` sem BoneMap, Mixamo com o `_mixamo.fbx`: igual ao `animacao.md` |
| 3. Quatro imagens | ✅ | `tpose.png` com textura e risco verde-água; `materiais.png`, `com_o_dono.png` e `leitura_topo.png` com a lâmina que reflete |

Pior vão da patela nas outras ações: `attack` 2,3; `hit` 3,1; `walk-loop` 4,0; `spawn` 4,2 mm (a partir do 58). No `attack` ela entra até
5,9 mm no osso, do lado escondido. Inspetor sem problemas nas duas versões.

**Aceito pelo Diretor:** os dez GIFs e `silhueta.png` ainda têm a patela antiga, 1 a 2 px de diferença.

### Frases a acertar (não bloqueiam)
1. **[Diretor] `ficha.md`, Personalidade: "não faz som" é falso.** O roteiro lhe dá o roçar de junco, o estalo de osso e a batida do cabo no
   chão. Trocar por "não fala".
2. **[Diretor] `ficha.md`, Ressalvas:** "ainda não foram abertas no Godot, na Unity nem no Mixamo" está sob "Não se notam na câmera do
   jogo", e não é esse tipo de ressalva. Separar.
3. **[Diretor] `ficha.md`, Visual:** "roceiros de chuva" está trocado; seria "capa de chuva dos roceiros". E os objetos de `props/` saem sem
   textura: vale avisar na tabela.
4. **[Animador] `animacao.md`:** o pior vão da patela no `walk-loop` é 4,0 mm (quadro 25, perna direita), não 3,3.

## Variantes — 2026-12-24

**Veredito:** APROVADO

As quatro malhas e a `death_elite` cumprem o `design-variantes.md`. Nenhuma correção obrigatória.

### Arquivos
| Item | Status | Observação |
|---|---|---|
| Triângulos | ✅ | Leve: 3 968, 3 995, 3 991 e 3 995. Cheia: 11 884, 11 934, 11 944 e 11 892 |
| Estrutura | ✅ | 4 malhas, 1 material, 58 ossos, 11 ações, nenhum caminho de máquina |
| `comum` igual à aprovada | ✅ | Pontos, triângulos, UV e pesos idênticos nas duas versões. O atlas ganhou três ladrilhos num bloco que ela não usa. Ações antigas: até 0,16 mm |
| `.fbx` igual ao `.glb` | ✅ | Mesmos nomes, ossos e ações, mesma pose (ver observação 3) |

### As quatro
| Item | Status | Observação |
|---|---|---|
| `rala` | ✅ | Os vãos são vãos: atrás deles vê-se escuro ou osso inteiro. O úmero cortado aparece tanto quanto na `comum` (na leve, média de 0,09 cm² contra 0,07; pico de 9 nas duas) |
| `remendada`, por trás | ✅ | O remendo das costas e o do ombro assentam na palha e dobram com ela em `attack`, `attack_2`, `attack_wide` e `spawn`. Não esticam nem furam. Costura legível de perto |
| `elite` | ✅ | A asa lê-se dos oito lados a 64 px, também de perfil. Lâmina maior evidente |
| Ações pedidas | ✅ | Nas quatro, a arma não toca a capa em nenhum quadro medido, e a capa não toca braço nem crânio fora da `death`, `death_elite` e `spawn`, como na `comum` |

**A `rala` a 64 px serve como variação de grupo.** Ninguém vai dizer "aquele é o ralo", mas a beira roída e o contorno torto bastam para a fila não parecer carimbada. Funciona pior de
frente, onde o crânio tapa a capa. O sorteio de tom do junco do `design-variantes.md` ajuda; não vale gastar mais malha nela.

### `death_elite`
| Item | Status | Observação |
|---|---|---|
| Capa assenta | ✅ | A asa esquerda desce ao chão no 36–38 e fica. A direita dobra no 47 sobre os ossos. Do 66 ao fim nada se mexe mais de 3 mm |
| Lâmina | ✅ | 0 mm no fim; no pior quadro, 1,7 para dentro (o 8) na leve e 0 na cheia. Com a `death` comum, a lâmina grande entraria 20 |
| Crânio e franja no fim | ✅ | O crânio espreita debaixo da asa, de frente. As franjas cruzam-lhe a testa: só se nota rente ao chão e de perto. A 52° a capa tapa |
| Leitura a 64 px | ✅ | Monte de palha tombado, ossos à frente, lâmina ao lado. Distingue-se da queda do comum |

**O que olhei.** Leve: as quatro paradas de oito lados a 45°, 52° e rente, a 64 px de oito direções; sete ações em doze quadros, de frente e de costas; closes das capas `rala`, `remendada` e `elite`
em quatro a sete quadros, de seis ângulos; `death_elite` em dez quadros de quatro lados e o fim de doze. Cheia: o fim da `death_elite` e as medidas; não vi as outras ações da cheia em imagem.
Os cruzamentos foram medidos nas 11 ações, a cada 2 quadros, na leve.

### Observações menores (não bloqueiam)
1. **[Animador] `death_elite`, fim, visto de trás à direita e rente ao chão:** a beira da asa fica a uns 33 cm do piso, com vazio por baixo. Lê-se como palha dura pousada nos ossos; a 45° e 52° não se nota.
2. **[Materiais] Sombra preta entre as camadas da capa na leve**, com sombra ligada: é a sugestão 1 da rodada 1, vale para as quatro malhas. `light.shadow.bias = -0.002` no jogo.
3. **[Animador] Quem abrir o `.fbx` no Blender** verá pernas e mãos fora do lugar na `death` e na `death_elite`: o importador liga ossos em cadeia e ignora o deslocamento deles. Desligando `Connected`, fica igual ao
   `.glb`. O arquivo está certo, e o aprovado faz o mesmo. Vale uma linha no `animacao.md`.
4. **[Estúdio de Jogos] A malha `elite` precisa da `death_elite`:** com a `death`, a lâmina entra 20 mm no chão e a capa paira.
