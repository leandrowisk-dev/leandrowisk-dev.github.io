# Venâncio Cardo — Pedido

## Pedido original
> Eu quero um necromante medieval

## Briefing
- **Conceito:** Irmão Venâncio Cardo, ex-monge copista de um mosteiro ibérico do
  século XIV que, depois de enterrar quase toda a sua comunidade na Peste Negra,
  descobriu nos livros proibidos da biblioteca como "ouvir" — e depois levantar —
  os mortos. Necromante moralmente ambíguo: não é um vilão de desenho, acredita que
  está fazendo o certo, e o preço disso aparece no corpo e nas escolhas dele.
- **Tom:** fantasia medieval sombria, melancólica e inquietante, sem gore nem
  violência gráfica (adequado a 12+).
- **Público/uso:** personagem para jogo ou história de fantasia (pode ser
  antagonista ou aliado perigoso).
- **Estilo visual alvo:** humano 3D realista e riggado (esqueleto Mixamo), legível de longe; silhueta
  forte e reconhecível.

## Premissas assumidas
- O pedido não trazia nome, gênero, idade, tom nem papel; o Diretor definiu tudo
  isso abaixo.
- Nome: Venâncio Cardo (slug `venancio-cardo`), homem, por volta de 50 anos,
  aproximadamente 1,75 m.
- Ambientação: Península Ibérica, por volta de 1350 (Peste Negra), com magia real
  mas discreta e temida.
- Necromancia como "ouvir e chamar" os mortos: espíritos, ossos animados e luz
  fria. Nada de cadáveres em decomposição explícita.
- Um objeto-chave ligado ao passado de copista (livro, pena, relicário etc.) fica
  a critério do Roteirista.
- Sem companheiro morto-vivo no modelo 3D (pode existir na história e nos prompts).

## Log
- 2026-12-21 — Diretor: briefing aberto.
- 2026-12-21 — Roteirista: roteiro.md entregue (objeto-chave: Livro dos Defuntos acorrentado ao cinto; âncoras: mãos diferentes, cajado-gancho com campainha, tinteiro de luz fria, hábito com capuz, postura curvada).
- 2026-12-21 — Designer: design.md, design.json (9 cores, azul_finados emissivo) e prompts-imagem.md entregues.
- 2026-12-21 — Diretor: o usuário pediu humano REALISTA com esqueleto pronto (Godot, Mixamo, Unity e web). Modelagem blocada interrompida; design volta ao Designer para adaptação.
- 2026-12-21 — Designer: design adaptado ao humano realista (rig Mixamo, altura de 1,72 m, curvatura na pose de apresentação, 35 peças com técnica de rig).
- 2026-12-21 — Roteirista: âncoras reforçadas para leitura de necromante (referências de gênero).
- 2026-12-21 — Designer: redesign com referências de necromante (capuz com olhos acesos, cajado com crânio, relíquias de ossos, farrapos, cor espectral única).
- 2026-12-21 — Modelador: modelo refeito com o design de necromante (2 iterações, 85 082 triângulos, inspeção sem problemas).
- 2026-12-21 — Revisor (rodada 3): parece necromante; CORREÇÕES: Designer ratificar pose, livro e olhos; menores para Modelador e Roteirista. Diretor: criados os setores Props e armas e Materiais; o Venâncio passa por eles nesta rodada.
- 2026-12-21 — Roteirista: origem do crânio do cinto ajustada (anônimo e coerente com o Livro dos Defuntos).
- 2026-12-21 — Designer: pose, livro e olhos ratificados; superfícies e setor de cada peça definidos para Props e Materiais.
- 2026-12-21 — Animador: 39 ossos extras e animações; design v2 (ampulheta, escapulário com coluna de vértebras).
- 2026-12-22 — Refeito a pedido do usuário para tirar a aparência de plástico: pano simulado, armadura de osso, ferro e couro, texturas pintadas.
- 2026-12-22 — A pedido do usuário: sem cauda no capuz, sem almas, capa curta, cajado novo, um só ataque e morte refeita.
- 2026-12-22 — Seis kits de armadura e arma (Couro, Ferro, Aço, Gravado, Encantado, Abismo).
- 2026-12-22 — Revisor (rodada 4): aprovado com ressalvas, 10 consertos feitos. Rodada 5: APROVADO.
- 2026-12-22 — Diretor: personagem aprovado e fechado (ficha.md).
- 2026-12-23 — Usuário definiu: o necromante é o vilão da história e quer tomar a vila dos camponeses. Roteiro volta ao Roteirista; modelo, kits e animações não mudam.
- 2026-12-24 — Designer: níveis 2 a 6 das linhas Do Claustro e Da Cova redesenhados só com cor, rugosidade e metal (`kits/design-familia-2.md`, 7; `kits/design-armas-novas.md`, 5).
- 2026-12-25 — Diretor: linha Do Claustro aprovada (seis peças, carta e níveis 1 a 6), agora com o Revisor; entrou no seletor do painel.
- 2026-12-25 — Revisor: linha Do Claustro APROVADA inteira (Barra, Sandálias e furos do corpo corrigidos; níveis 3 e 6 com as zonas claras 15% mais escuras).
- 2026-12-25 — Diretor: Gadanha aprovada, cheia (7 673 triângulos) e leve (2 335), seis níveis; vai ao Revisor. Entrou no seletor do painel. Segue a Matraca.
- 2026-12-25 — Revisor: Gadanha, tudo certo menos a cor do nível 3, que de longe parece o 4. Diretor: dorso do 3 em aço, latão só na argola e no sino.
- 2026-12-25 — Revisor, rodada 2: Gadanha APROVADA, seis níveis.
- 2026-12-25 — Matraca modelada, cheia e leve, seis níveis. Vai ao Revisor. Os dois `corpo.glb` com o osso novo só entram depois da aprovação.
- 2026-12-25 — Pedido do jogo (visto na Godot): na `attack_3`, 0,35 a 0,60 s, de costas, a barra clara da capa do corpo sai por cima do Cilício (`peito_t1b`) no ombro direito. Corrigir na peça; não mexer nas imagens dos níveis.
- 2026-12-25 — Revisor: Matraca APROVADA. Os `corpo.glb` com `sec_matraca_1` entram. No inventário, mostrá-la fechada. Por fazer: imagem de luz virada nas versões cheias da Matraca e da Gadanha.
- 2026-12-25 — Pega curta, seis ações: `idle_light-loop`, `walk_light-loop`, `run_light-loop`, `clap_1` e `clap_2` (estalo a 0,35 s, ciclo 0,60), `clap_strong` (0,45 s). Os cortes `attack_light_1` a `4` ficam para a Raspadeira.
- 2026-12-25 — O usuário viu as armas novas: "A gadanha deveria ser uma foice" e não gostou da Matraca. A Matraca sai do jogo, com os três estalos; a Gadanha passa a Foice, com lâmina em meia-lua. Ficam idle_light, walk_light e run_light, para qualquer arma curta.
- 2026-12-25 — Designer: Foice em duas formas, A (de ceifeiro) e B (de guerra). Prancha de conceito em curso; o usuário escolhe.
- 2026-12-25 — Arma curta: `idle_light-loop`, `walk_light-loop` e `run_light-loop` aceites pelo Diretor, provadas com uma arma neutra de 50 cm. Vão ao Revisor junto com os golpes da arma que o usuário escolher. Para esse dia: o braço da arma quase não balança na corrida; `hit`, viradas, `dash` e `death` começam na guarda do cajado.
- 2026-12-25 — Ombro direito do Cilício (`peito_t1b`) corrigido, cheia e leve; aceite pelo Diretor. O Revisor vê-o junto com a Foice (olhar a `ult_tenebrae`).
- 2026-12-25 — Prancha da Foice mostrada ao usuário: forma A (de ceifeiro) ou B (de guerra), e os seis níveis. **Espera a escolha dele.** Os acertos do contorno da B estão em `conceitos/foice.py`.
- 2026-12-25 — **O usuário escolheu a Foice B (de guerra).** Vai ao Modelador, com a prancha como alvo.
- 2026-12-25 — Varinha e Grimório desenhados, duas formas cada (`kits/design-varinha-grimorio.md`). Vão à prancha; a escolha é do usuário.
- 2026-12-25 — Foice B modelada nos ficheiros `arma_gadanha` (cheia 8 185 e leve 2 379 triângulos, seis níveis); aceite pelo Diretor, vai ao Revisor com o ombro do Cilício e as três ações de arma curta.
- 2026-12-25 — Prancha da Varinha mostrada ao usuário: A (osso torcido) ou B (garra). **Espera a escolha dele.**
- 2026-12-25 — Revisor: APROVADOS a Foice de guerra, o ombro do Cilício e as três ações de arma curta. A Varinha tem de ser vista também do lado esquerdo dele antes de fechar o modelo.
- 2026-12-25 — **O usuário escolheu a Varinha A (osso torcido).** Vai ao Modelador; a prancha dos seis níveis é refeita nesta forma, para ele ver.
- 2026-12-25 — Decisão do usuário: um visual só por arma e por armadura. Varinha, Grimório e Da Cova deixam de ter seis níveis. Prancha das duas formas do Grimório enviada a ele.
- 2026-12-25 — **O usuário escolheu o Grimório B, "Livro proibido".** Um segundo livro, na mão esquerda; o da cintura fica. Vai ao Modelador depois da Varinha.
- 2026-12-25 — Varinha modelada (forma, encaixe e folgas aprovados pelo Diretor); a pintura é acertada pela prancha. Encomendadas `drink`, `staff_bolt`, `wand_1` e `wand_2`; conceito do frasco da poção em curso.
- 2026-12-25 — Pintura da Varinha aprovada pelo Diretor (segue a prancha). Vai ao Revisor junto com `wand_1` e `wand_2`.
- 2026-12-25 — Desenhadas duas ideias para a armadura com pano próprio: A, Manto de Finados (sino e capuz em arco), e B, Manto do Cardo. O Designer recomenda a A. Vão a conceito, para o usuário escolher.
- 2026-12-25 — Conceitos enviados ao usuário: frasco da poção (A, bojo, e B, ampola na garra) e linha Da Cova, com um visual só.
- 2026-12-25 — **O usuário escolheu o frasco A (de bojo), aprovou a armadura Da Cova da prancha e aceitou a pintura 3 na linha Do Claustro e a 3 na Foice.** O frasco vai já ao modelo; a Da Cova, depois do essencial.
- 2026-12-25 — `drink` e `drink_run` (beber a correr com arma comprida) prontas e aceites pelo Diretor; o Revisor vê-as com os golpes seguintes.
- 2026-12-25 — `staff_bolt`, o tiro do Cajado, pronta e aceite pelo Diretor; vai ao Revisor com `drink` e as da Varinha.
- 2026-12-25 — Livro proibido modelado e pintado, aceite pelo Diretor. **Não entra no jogo ainda:** com as ações de hoje fica pendurado de lado e corta a saia. Precisa de parado, andar e correr próprios, e de acertos em `dash`, `hit` e `death`; rascunho provado em `kits/provas/grimorio_acoes.py`.
- 2026-12-25 — Frasco da poção de vida (forma A) modelado, com e sem rolha, e ícone do botão; aceite pelo Diretor.
- 2026-12-25 — `wand_1` e `wand_2` prontas e aceites pelo Diretor. Vão ao Revisor com `drink`, `drink_run`, `staff_bolt`, a Varinha, o frasco e o Livro proibido.
- 2026-12-25 — O usuário viu a folha da Varinha: "O braço dele quebrou?". O Diretor aprovara mal: `wand_1` e `wand_2` voltam ao Animador (ombro arrancado para a frente, mão à cintura, punho em V, manga esquerda solta). Saem da ronda do Revisor.
- 2026-12-25 — Prancha da armadura de manto (A, Finados; B, Cardo) enviada ao usuário. O Diretor recomenda a A, mais escura e com as costas menos parecidas com um véu. **Espera a escolha dele.**
- 2026-12-25 — Revisor: APROVADOS `drink`, `staff_bolt`, frasco e ícones, modelos da Varinha e do Livro proibido. `drink_run` volta ao Animador (cotovelo direito alto demais), junto com `wand_1` e `wand_2`.
- 2026-12-25 — Tiros da varinha, segunda versão: ombro, cotovelo e manga esquerda resolvidos; falta o punho, que se corrige rodando a varinha na palma. `drink_run` corrigida.
- 2026-12-25 — Armadura de manto: o usuário escolheu a A "do jeito que está" (azul, costas e barra como na prancha `conceitos/manto_1_formas.png`), sem os acertos que o Diretor sugeriu. Vai ao modelo.
- 2026-12-25 — Tiros da varinha, terceira versão, aceite pelo Diretor: varinha rodada 42° na palma, punho a 30°, dedos à volta do cabo, mozeta sem bico. Ponto do tiro no osso: (−0,034; 0,403; 0,361). Vai ao Revisor.
- 2026-12-25 — `wand_1`, `wand_2`, os três `*_light-loop` e `drink_run` **aprovados** na revisão.
- 2026-12-26 — Armadura Da Cova **APROVADA** na primeira revisão; no painel e avisada ao Estúdio de Jogos.
- 2026-12-26 — Manto de Finados **APROVADO** na rodada 2, com `dash`, `attack_1` a `3`, `attack_blade`, `scythe_spin`, `shroud` e `pit` corrigidas; no painel e avisado ao Estúdio de Jogos.
- 2026-12-26 — Livro proibido: as 11 ações **APROVADAS** na rodada 2; no painel e avisado ao Estúdio de Jogos. A lista do essencial está completa.
- 2026-12-27 — `ult_ossuary` **aprovada**: crava o cajado aos 0,40 s, arranca a Besta da terra aos 0,90 s; cancela aos 1,10 s. Tempos e misturas em `animacao.md`.
- 2026-12-27 — O usuário recusou o capuz do Manto de Finados: "extremamente grande e desproporcional, ridículo". O Modelador redesenha a forma; só vira peça depois de ele ver a imagem.
- 2026-12-27 — Capuz novo desenhado (`conceitos/manto_capuz.jpg`, antes e depois) e mostrado ao usuário. Só vira peça com o sim dele. Na peça: recuar o capuz de base por baixo para os olhos se verem na câmera do jogo; limpar o pano debaixo do queixo; provar a cabeça a baixar e virar.
- 2026-12-27 — **Capuz novo APROVADO pelo usuário** ("Sim"). Modelador faz a peça nas duas versões.
- 2026-12-27 — Capuz novo pronto, cheio e leve (`conceitos/manto_capuz_final.jpg`), aprovado pelo Diretor e entregue. Retoques de animação guardados, sem data, porque não se veem na câmera do jogo: `run-loop` (o báculo entra 35 a 55 mm no capuz, quadros 9 a 14), `death` e `death_book` (a beira do capuz entra 66 a 68 mm no chão), `attack_blade`, `dash` e `run_light-loop` (toques breves).
- 2026-12-30 — O usuário: a Varinha "não parece uma varinha de verdade, não segura como uma varinha de verdade". A aprovação da Varinha fica sem efeito; refazer forma e pega, conceito primeiro, depois de acertar a pega na da Bruxa do Fogo.
- 2026-12-30 — O usuário pediu: refazer a Varinha. Conceito novo em curso, duas opções, com a pega da varinha da Bruxa do Fogo.
- 2026-12-30 — Varinha refeita em desenho (`conceitos/varinha_3.jpg`), A osso fino ou B madeira negra; o Diretor recomenda a B. **Espera a escolha do usuário.**
- 2026-12-30 — **O usuário escolheu a varinha A, osso fino.** Vai a modelo; depois o Animador refaz a pega em `wand_1` e `wand_2`.
- 2026-12-30 — Varinha de osso fino modelada e aceite pelo Diretor. O Animador refaz dedos, `wand_1` e `wand_2`; até lá a mão ainda está na pega antiga e o jogo não a deve importar.
- 2026-12-30 — Pega nova e tiros `wand_1` e `wand_2` refeitos e aceites pelo Diretor. Fica anotado: na `death` a varinha não deita por completo no chão.
- 2026-12-30: o usuário aprovou a pegada fechada da varinha e as poses de duelo ("Sim"); o golpe não pode parecer gesto de maestro.
- 2026-12-30: o usuário aprovou os golpes da varinha ("Sim, aprovo os golpes da varinha").
