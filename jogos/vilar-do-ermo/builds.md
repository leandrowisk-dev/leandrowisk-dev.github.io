# Vilar do Ermo: o jogo depois de zerar, e a ordem de construir

Desenho de 2026-12-24, ainda não construído. **O que é do jogador** (classes, armas, armaduras, joias, atributos, elementos, árvore, combate, builds) **mudou para o [livro](livro/LEIA.md).** Aqui ficam o Inverno, as Vigílias, as fatias, o save e o espaço para crescer. Os números das seções não mudaram, porque outros documentos apontam para eles.

| Seção antiga | Agora |
|---|---|
| 1, Árvore; 1.6, nível a nível | [arvore.md](livro/arvore.md) |
| 2.1 a 2.4, peças, poderes, Scriptorium, comparar | [equipamentos.md](livro/equipamentos.md) |
| 2.5, Atributos | [atributos.md](livro/atributos.md) |
| 2.6 e 2.7, Joias e conjuntos | [joias.md](livro/joias.md) |
| 2.8, Elementos | [elementos.md](livro/elementos.md) |
| 2.9, Elemento nas peças | [armas.md](livro/armas.md) e [elementos.md](livro/elementos.md). Os pares saíram |
| 3, Builds, e quem brilha em que cidade | [arvore.md](livro/arvore.md) e [combate.md](livro/combate.md) |
| 5.1 a 5.3, a conta e os tetos | [combate.md](livro/combate.md) |
| 6.3, os blocos de dados | `livro/dados/`, um arquivo por assunto |

**Decisões que mudaram**
1. **Há crítico,** com sorte que não seca. O golpe forte contado virou limiar de crítico.
2. A árvore tem 6 escolas em abas, 24 habilidades e 6 Ultimates; antes, 3 ramos e 6 habilidades.
3. **Seis grupos de dano** na conta, e o Necrológio à parte; antes, sete.
4. **Quatro habilidades desde o nível 10,** e a Ultimate; o vale continua com 3.
5. Os pares de elemento e a Rubrica no golpe saíram.
6. Os textos longos das seis builds de Caminho viraram linhas de `builds.json`; as oito misturas livres, também.

## 0. O que vem do gênero
**Aviso:** a rede daqui bloqueia os sites. Os fatos vêm de **resumos de busca**; nenhuma página foi aberta inteira. Onde as fontes discordam, está dito.

| Diablo IV hoje | Fonte | O que virou aqui (escolha nossa) |
|---|---|---|
| Árvore refeita em abril de 2026: passivos saíram dela, e cada habilidade tem ramos próprios | [Xbox](https://news.xbox.com/en-us/2026/04/22/diablo-4-skill-tree-overhaul/), [Icy Veins](https://www.icy-veins.com/d4/news/diablo-4-skill-tree-rework-deepens-buildcraft-like-never-before/) | Cada habilidade tem 3 **Variações** que se excluem. Mantivemos passivos, porque aqui são só 6 habilidades |
| Passiva-chave no fim da árvore, só uma (modelo anterior; [uma fonte](https://www.diablobytes.com/diablo-iv/guides/skill-tree-rework/) diz que saíram) | [Sportskeeda](https://www.sportskeeda.com/mmo/all-diablo-4-necromancer-key-passives-explained) | **Caminho**, no meio da árvore e não no fim, para a build nascer cedo |
| Livro dos Mortos: escolher o tipo de lacaio ou **sacrificá-lo** por um bônus permanente | [Maxroll](https://maxroll.gg/d4/resources/necromancer-book-of-the-dead), [Ginx](https://www.ginx.tv/en/necromancer-book-of-the-dead) | Caminhos do Abade (poucos e grandes) e do Silêncio (nenhum em campo) |
| Lacaios passam para dentro da árvore em 2026 | [PC Gamer](https://www.pcgamer.com/games/rpg/diablo-4-lord-of-hatred-has-a-special-gift-for-necromancers-who-want-to-be-surrounded-by-28-skeletons-and-druids-who-hate-being-bears/) | Um livro só, sem segunda tela |
| Desfazer peça lendária guarda o poder no Códice, reutilizável | [Icy Veins](https://www.icy-veins.com/d4/guides/legendary-aspects-codex-of-power-guide/), [PC Gamer](https://www.pcgamer.com/diablo-4-legendary-crafting) | Raspar uma peça passa a poder para o **Livro das Margens** |
| Têmpera deixou de ser sorteio; aprimorar melhora a qualidade (2.5). Outra fonte descreve de outro jeito | [Blizzard](https://news.blizzard.com/en-us/article/24242857), [Icy Veins](https://icy-veins.com/d4/news/diablo-4-devs-explain-why-tempering-and-masterworking-changed/) | **Emendar** escolhe a linha; **Iluminar** nunca falha |
| Tormento vai a 12 níveis e abre pelo Fosso (o degrau exigido varia por fonte) | [GamesRadar](https://www.gamesradar.com/games/diablo/its-going-to-be-really-f-ing-hard-diablo-4-is-getting-8-new-difficulty-tiers-in-lord-of-hatred-because-blizzard-wants-op-builds-to-actually-have-to-try/), [Mobalytics](https://mobalytics.gg/diablo-4/guides/endgame-torment-progression-guide) | 6 Invernos, abertos por Vigília ou pelo vale |
| Masmorra do Pesadelo: regras boas e ruins num sigilo | [Mobalytics](https://mobalytics.gg/diablo-4/guides/nightmare-dungeons) | Vigília: 1 regra boa e 1 a 3 ruins, escolhida entre 3 páginas |
| Planos de Guerra: o jogador monta a própria lista de atividades | [Icy Veins](https://www.icy-veins.com/d4/guides/war-plans-overview/) | O **Rol** do Inverno, 5 tarefas em qualquer ordem |
| Tabuleiro de paragon: nós comuns, raros e um lendário por tabuleiro | [Maxroll](https://maxroll.gg/d4/resources/paragon-boards) | **Necrológio:** 2 páginas de 5 × 5 |

| Quatro atributos comuns, um principal por classe; as fontes discordam do que cada um dá em cada classe | [Sportskeeda](https://www.sportskeeda.com/esports/diablo-4-primary-stats-effects-every-class-explained), [Blizzard Watch](https://blizzardwatch.com/2023/06/06/core-stats-diablo-4/) | **Força, Saber, Voz e Vigor**, com o mesmo efeito em toda classe (2.5) |
| Dano soma dentro de um grupo e multiplica entre grupos | Resumo do Diretor, sem página para citar | Seis grupos à vista, com teto (`livro/combate.md`) |
| Talismã: um selo abre espaços de amuleto, com bônus de conjunto | [Icy Veins](https://www.icy-veins.com/d4/guides/talisman-system-overview/), [Blizzard Watch](https://blizzardwatch.com/2026/04/29/use-seals-charms-diablo-4s-new-talisman-system/) | **2 anéis, 1 amuleto e 1 selo** (2.6), conjuntos de 2 e de 4 (2.7) |
| Cubo: três peças viram uma | [Grindout](https://grindout.com/diablo-4/guides/talismans), só para selos | **Juntar**, no Scriptorium, sem sorte ruim |
| Crítica: depois do nível 30 a 40 sobram pontos sem escolha interessante | Forbes, lida pelo Diretor; não a achei na minha busca. Queixa parecida: [Den of Geek](https://www.denofgeek.com/games/diablo-4-skil-tree-update-patch-notes/) | Tabela do nível 1 ao 30 (1.6) |
| Dano físico de um lado; fogo, raio, frio, veneno do outro, com uma resistência para cada um | [Sportskeeda](https://www.sportskeeda.com/mmo/what-physical-non-physical-damage-diablo-4), [resistências](https://sportskeeda.com/mmo/how-elemental-resistance-work-diablo-4) | **Elementos** com estado próprio (2.8). Resistência só ao que alguém usa contra ele (2.9) |
| Cada encaixe tem um bônus de nascença e a sua lista de sorteio: bota mexe em movimento, arma em dano, joia em resistência. Raro com 1 de nascença e 2 a 4 sorteados, conforme a fonte | [Game8](https://game8.co/games/Diablo-4/archives/415776), [Maxroll](https://maxroll.gg/d4/resources/equipment), [Segmentnext](https://segmentnext.com/diablo-4/mechanics/item-affixes); a esquiva da bota e a resistência a um elemento, do Diretor | Cada encaixe tem uma família **de número** e uma **de jeito** (2.1); arma de elemento e resistências (2.9) |
| Grupo: cada um vê vida e dano na própria medida; saque individual; quem está mais atrás na história deve convidar | [Windows Central](https://www.windowscentral.com/gaming/diablo-4-dev-sheds-light-on-campaign-co-op-progression-party-scaling), [GamesRadar](https://www.gamesradar.com/diablo-4-lead-clarifies-how-campaign-co-op-progress-will-work), [Maxroll](https://maxroll.gg/d4/resources/multiplayer) | Seção 7.4 |
| Necromante do Diablo IV: osso, sangue, treva, mortos; arma define o ritmo do golpe | [Wowhead](https://cn.wowhead.com/diablo-4/cn/guide/classes/necromancer/overview), [GGRecon](https://www.ggrecon.com/guides/diablo-4-necromancer-skills/), [Sportskeeda](https://www.sportskeeda.com/mmo/best-two-handed-scythes-diablo-4) | 6 escolas da **nossa** história: mortos, osso, cova, frio, brasa, ladainha. Sem sangue |
| Bônus por tipo de arma | [Icy Veins](https://icy-veins.com/d4/news/weapon-changes-in-diablo-4-season-5) | O tipo muda o **golpe**, e não um número |
| Cada arma tem o seu golpe de base, e troca-se de arma na luta | [PoE2 Wiki](https://www.poe2wiki.net/wiki/Default_attack), [Maxroll](https://maxroll.gg/poe2/resources/weapon-swap-mechanics) | Golpe por arma, sim; troca na luta, não: falta botão no polegar |
| No celular: 1 golpe e 4 habilidades | [Blizzard](https://news.blizzard.com/en-us/article/23572633/character-and-skill-progression-in-diablo-immortal), [TecMundo](https://www.tecmundo.com.br/voxel/239873-diablo-immortal-veja-classes-skills.htm) | 3 habilidades no vale, 4 desde o nível 10, mais a Ultimate |
| Ultimate que carrega batendo, em botão próprio | [Game8](https://game8.co/games/Diablo-Immortal/archives/377352) | A barra enche lutando |
| 5 classes com 3 especializações cada | [Maxroll](https://maxroll.gg/last-epoch/resources/class-and-mastery-introductions) | 6 classes; o Caminho faz o papel da especialização |
| Pacotes de conteúdo carregados à parte | [Godot](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_pcks.html), [fórum](https://forum.godotengine.org/t/lazy-loading-scenes-resources-from-a-server/47301) | Seção 6.6 |

## 4. Depois de zerar
**Por que voltar:** build nova para provar, poder que falta, Inverno mais fundo, degrau mais fundo, e um mundo que não para: **levas** de gente nova, **eventos** que mudam a cara do mapa e **Cadernos**, a nossa temporada (`eventos.md`). A campanha acaba; a guerra, não. **Na história:** é sempre o **mesmo Inverno, que não acaba**. Ele torna a abrir o livro na primeira folha e relê: as casas estão outra vez de pé,
com as mesmas pessoas e os mesmos chefes, com mais medo e mais preparo. Nunca chega a primavera, e ninguém envelhece. **O que a pena já escreveu fica:** o que ele ganhou, e o nome de quem o deu.

### 4.1 Ciclo
| Tempo | O que se faz |
|---|---|
| 4 min | Uma **Vigília**, um evento grande, ou 1 a 2 quarteirões |
| 20 min | O vale num nível do **Inverno**, com o Rol |
| 1 h | Um nível do Inverno vencido: 2 vales e 5 Vigílias, 3 a 6 níveis |
| 5 a 6 h | Nível 30, com a build inteira (previsão) |
| 2 a 3 h | Um **Caderno** vira: outra regra do mundo, outro evento em alta |
| Depois | Necrológio, Vigília sem fundo e levas que pesam sempre mais |

### 4.2 O Inverno, em seis níveis
**"Inverno 3", neste documento e em `resistencia.md`, é o nível 3 do mesmo Inverno, nunca o terceiro ano.** Na tela aparece só o nome, sem número de ano nem data. O nome não muda mapa nem tempo.
| Nível | Nome | O livro diz |
|---|---|---|
| 1 | **Geada** | "A água da pia amanheceu dura. A vila ainda tem lenha." |
| 2 | **Neve na serra** | "Já não se passa para o outro lado." |
| 3 | **Fumo raro** | "Contei as chaminés acesas. São menos." |
| 4 | **Lenha contada** | "Queimam as portas das casas vazias." |
| 5 | **Noite comprida** | "As vésperas emendam nas matinas." |
| 6 | **Sem manhã** | "O galo calou-se. Ninguém pergunta o dia." |

**Onde:** na estante do mosteiro, com o vale tomado. **Abre o seguinte:** ter as três cidades ao mesmo tempo, uma vez; ou vencer a Vigília de degrau 3 × (número do nível); ou calar o vale uma vez (`resistencia.md`, 3.5). Ninguém é obrigado a subir: em cada nível as levas continuam. Cidade que cai depois não fecha nada. Pode voltar a um mais baixo quando quiser.

| Nível do Inverno | Nível dele esperado | Vida deles | Dano nele | Dano no lacaio | Nível da peça | Lavrado / Relíquia | Experiência | Entra |
|---|---|---|---|---|---|---|---|---|
| Vale (hoje) | 1 a 9 | 1 | 1 | 1 | 1 a 3 | 10 / 2% | 1 | |
| 1 | 9 a 15 | 1,9 | 1,9 | 1,5 | 4 | 14 / 3% | 1,3 | O preparo de n = 1 já na primeira cidade |
| 2 | 15 a 19 | 2,6 | 2,2 | 1,8 | 4 | 16 / 4% | 1,6 | Rezadeira em qualquer cidade |
| 3 | 19 a 23 | 3,3 | 2,7 | 2,1 | 5 | 18 / 5% | 1,9 | Chefes com o segundo truque |
| 4 | 23 a 26 | 3,8 | 3,0 | 2,5 | 5 | 20 / 6% | 2,2 | Dois grupos vizinhos acordam juntos |
| 5 | 26 a 30 | 4,8 | 3,5 | 2,8 | 6 | 22 / 8% | 2,6 | Duas tramas ao mesmo tempo, a segunda pequena |
| 6 | 30 | 5,5 | 3,8 | 3,0 | 6 | 24 / 10% | 3,0 | Um Capataz em todo grupo de 5 ou mais |

- **Conta:** multiplicador do Inverno sobre a F de sempre (0, 2, 4 na ordem prevista). A F não sobe; a coluna "Entra" soma com as de cima.
- **Mudar de nível do Inverno** (pergunta antes): cidades, corrupção, lugares, guerra e hábito recomeçam. **Ficam:** a memória da Resistência, nível, Página, peças, livro, tinta, notícias, contas e marco do mosteiro, para onde ele vai com o exército.
- **Contas do exército** ficam no herói: as 3 do vale são para sempre, mesmo que a cidade caia, e a reconquista não dá outra. Mais uma no nível 12, 18 e 24, além do teto de 7 (+8% cada, como hoje).
- **Nomes arrancados** e velas da ermida dão calor e ponto **só na primeira vez**: nome escrito não se escreve de novo. No Inverno, arrancar dá 30 × nível de tinta e a F +1; tributo dá peças e guarda. Cidade de nomes arrancados não é retomada: na campanha, nunca; depois de zerar, por duas levas, e a F +1 dura o mesmo. Senão o calor cresceria sem fim.
- **Rol do Inverno**, 5 tarefas, uma peça Lavrada cada e, com as 5, um poder à escolha entre 3: tomar uma cidade sem cair; cortar ou apagar uma trama; 3 lugares do campo; um chefe em 60 s ou menos; uma Vigília com 2 regras ruins (até a fatia 5: tomar as três cidades).

### 4.3 Vigílias
**Onde:** na estante, **três páginas** à escolha, cada uma com chefe, regra boa e regras ruins à vista. Trocar as três: 5 de tinta. Sem chave para entrar.
**Motor:** o mesmo dos subterrâneos da Resistência, que nasce na Lapa (R3). Tema **cripta** desde o início; **gruta** e **adega** entram depois de vencida a casa.
**Como é:** uma região pequena (`expansao.md`, 4), 4 salas de 12 a 18 m e a do chefe. 6 a 8 pessoas por sala, 30 a 40 no total, 3 a 5 min. O exército entra.
**Morrer:** volta à porta da sala em 2 s, com 3 emprestados; na 3ª queda a página se fecha, sem perder nada. **Relógio:** nenhum; quem fecha em menos de 4 min sobe 2 degraus em vez de 1.
**Prêmio:** 3 peças (1 Lavrada), tinta 10 + 3 × degrau, 1 poder da lista do chefe em 35% das vezes, certa na 3ª vitória seguida.

**Degraus:** começa no 1; escolhe-se qualquer um até o maior aberto. O 3 vale o Inverno 1, o 6 o 2, até o 18 (Inverno 6), com o meio em linha reta. Do 19 em diante: vida × 1,06 e dano × 1,04 por degrau. Não tem fundo; a tela guarda o recorde por Caminho.

| Regra ruim (1 até o degrau 5, 2 até o 11, 3 depois) | Regra boa (sempre 1) |
|---|---|
| **Duas portas:** entram dois grupos juntos (o teto de 8 vale) | **Covas abertas:** cada sala começa com 2 corpos |
| **Linha fechada:** uma linha de 5 guarda a passagem da 2ª sala | **Mão quente:** dízimo em dobro |
| **Boca que chama:** uma Rezadeira por sala | **Sino mudo:** ninguém chega depois |
| **Terra dura:** o corpo dura 8 s | **Osso velho:** o primeiro erguido de cada sala é de elite |
| **Noite curta:** a mais de 5 m de uma candeia, perde 1 de calor por segundo, nunca abaixo de 20% | **Página rica:** mais uma peça |
| **Pé firme:** ninguém tropeça nem é empurrado, só preso | **Tinta fresca:** tinta em dobro |
| **Vizinho em pranto:** cada queda dá 6% de dano aos outros por 6 s, até 5 vezes | |
| **Osso leve:** lacaios com −25% de vida e +20% de velocidade | |
| **Casa cheia:** 2 pessoas a mais por sala | |

Nunca saem juntas: Duas portas e Casa cheia; Terra dura e Covas abertas. Nenhuma regra proíbe um Caminho, e pelo menos uma das três páginas não tem regra que **fere** o Caminho atual:
Terra dura fere Pira e Cova Rasa; Osso leve e Boca que chama, Procissão e Abade; Noite curta, Mão Fria; Pé firme e Vizinho em pranto, Silêncio.

### 4.4 Chefes
Os quatro que existem; os líderes das casas da Resistência entram na lista depois de vencidos. Cada um entrega mais um tipo de poder: é o motivo de procurar aquele.
| Chefe | Segundo truque, do Inverno 3 (ou degrau 9) em diante | Poderes dele |
|---|---|---|
| **A Caseira** | Uma Vizinha corre para o ferro a cada 20 s; se chega, entra gente | Erguer, Colher, Cortejo |
| **Estêvão e Constança Gil** | Com metade da vida, 4 dos deles formam linha por 12 s | Golpe, Sopro |
| **O Almotacé e o Cravo** | Ordem com 14 m, e 4 saem das portas atrás do Venâncio | Avançar, Mortalha |
| **Domingos** (só em Vigília) | A tenaz prende também um lacaio; estouro a até 3 m o faz largar | Estalar, Vala, Morte |

Se a lista do chefe ainda não tem poder construída, sai qualquer uma. Reforço de truque entra nos 8 vivos: sem vaga, espera.

### 4.5 Necrológio (depois do nível 30)
- A cada 4.000 de experiência (+3% por linha já escrita), 1 **linha**. Máximo 50.
- **Duas páginas abertas** entre quatro. Cada uma é uma grade de **5 × 5**, célula de 100, entrando pela borda e seguindo para o lado, em cima ou embaixo.
- 20 células comuns: +1% (alternando os dois campos da página). 4 cantos: +3%. O **centro** muda uma regra.

| Página | Campos | Centro |
|---|---|---|
| **Coro** | dano e vida de lacaio | Com mais de 2 lacaios, o dízimo também cura cada um em 3 de vida |
| **Cinzas** | habilidade, calor máximo | A cada 5 corpos gastos, a próxima habilidade sai sem custo e sem recarga |
| **Capítulo** | dano, dano em Vulneráveis | Derrubar alguém de lâmina presa solta uma lâmina de 4 m para trás dele |
| **Enfermaria** | menos dano recebido (metade do valor), calor | Ficar 4 s sem apanhar dá um escudo de 10% do calor |

Página cheia: 32% repartidos em dois campos, em conta própria `(1 + necrológio)`. Trocar é de graça no mosteiro. **Depois das 50**, a progressão é o degrau.

### 4.6 O que falta e é do Estúdio de Personagens (nada trava)
| Pedido | Para quê | Até lá |
|---|---|---|
| **[ESTÚDIO DE PERSONAGENS]** Venâncio leve, com kits 1 a 6 | Libera uns 15 MB da página; peças 4 a 6 com aparência própria; 14 lacaios; é também a porta do multiplayer | Kit 3 com outro tom de metal |
| **[ESTÚDIO DE PERSONAGENS]** Lacaio de elite (já é o nº 18) | Os três do Abade | Lacaio comum, escala 1,12 e risco mais forte |
| **[ESTÚDIO DE PERSONAGENS]** Alcaide e Corregedor (nº 38) | Chefes novos dos níveis 4 a 6 do Inverno | Os quatro de hoje |
| **[ESTÚDIO DE PERSONAGENS]** Martim, Maria, Sancha (nº 1, 2 e 5) | Gente nova nas salas; quem ataca de longe aperta a Mão Fria | Elenco de hoje |
| **[ESTÚDIO DE PERSONAGENS]** Venâncio: gesto de lâmina, 0,30 s | Mão Fria | `attack` |

História do Inverno conferida pelo Estúdio de Personagens em 2026-12-24: é um só e não acaba. Os nomes e textos dos seis níveis são daqui; o Roteirista pode trocá-los. A Vala se desenha com **fendas de luz e raiz**: mão de osso seria criatura.

## 5. Medir
### 5.4 O piloto
`medir_jornada.py --build <id>`: gasta pontos na ordem da lista `pilotos` (`livro/dados/necromante/builds.json`, campo `arvore`), escolhe peça pelo número principal do Caminho e **joga** do jeito dela:
| Build | O piloto precisa saber |
|---|---|
| Procissão | Não procurar corpo; ficar a até 8 m deles; Avançar sempre que pronto |
| Abade | Cerco quando 3 ou mais o cercam; recuar para trás dos três |
| Pira | Estalar quando um corpo pega 2 ou mais; não erguer com 4 lacaios de pé |
| Cova Rasa | Recuar até ter 2 corpos entre ele e o grupo; Vala em cima do corpo |
| Mão Fria | Manter 4 a 5,5 m; dar a volta na linha |
| Silêncio | Encher os nomes antes de entrar; Avançar no trecho apagado; sair do aviso |

**Primeiro a bancada** `medir_build`, para todas: nível 6, peças Marcadas 2 iguais, 40 pessoas em ondas de 8 com a mistura da F 4, 20 sementes. **Depois a jornada**, só para a linha de base e as builds que a fatia mexeu (3 ou 4).

| Medida | Como | Meta no vale |
|---|---|---|
| Dano por segundo | Dano feito ÷ segundos com inimigo acordado | 85 a 120% da referência |
| Calor perdido por luta | Já sai da jornada | Mediano 12 a 28% |
| Tempo de cada cidade | Entrar até o dobre | 85 a 115% da referência; nenhuma build primeira nas três |
| Mortes por vale, mediano | 24 jornadas por build, ordem CVP | 0,3 a 1,2 |
| Pior etapa, iniciante, CVP | Idem | 50% ou mais |
| Elemento | Mesma build com cada Rubrica, na bancada | Melhor ÷ pior: 1,15 ou menos |
| Uso | Parte do dano que vem do que o Caminho muda | 30% ou mais |
| Espalhamento | Pior ÷ melhor build em tempo de vale | 1,25 ou menos |
| **Sem Caminho, sem poder, arma de osso** | Linha de base, antes e depois de cada fatia no mesmo dia | Calor perdido dentro de 3 pontos do que está em `combate.md`, 5 |

Linha de base fora disso na fatia 1: nós de número de 9 para 7%. Fatia 3: a base do vale, até o nível 9, tem de sair **igual**: atributo e joia não existem lá, e peça até o nível 3 não traz a linha. Builds com poder acima de 120% na fatia 2: baixar as faixas em 20%, sem mexer nas cidades.
**Meta do Inverno** (fatia 3): mediano no nível esperado, 0,5 a 1,5 morte por vale; 15 a 25 min; nenhuma etapa abaixo de 50%. Fora disso, mexer só na linha daquele nível.
Com 24 jornadas uma morte muda uns 4 pontos: diferença menor que isso é sorte.

## 6. Construção
### 6.1 Fatias e levas
Cada fatia se joga e se publica sozinha. **Leva** = o pedaço do livro que entra: umas habilidades, uma arma e os poderes que fecham 1 a 4 builds. O campo `leva` de cada item diz a dele. **0 e G1 primeiro, E1 depois.**
| # | Entra | Leva do livro | Builds que se jogam | Pronto quando |
|---|---|---|---|---|
| **0** | A base: save 3, dono, conta única em **quatro partes** com atributos em 10, `elemento` em todo dano, `arma.tipo` lida do catálogo, carga de modelos por lista (6.6). Tudo invisível | – | Igual a hoje | Testes de hoje passam; linha de base parada |
| **G1** | A guerra viva | – | O vale contra-ataca | Critérios de `resistencia.md` |
| **E1** | A terra transborda | – | O mapa muda de cara | `eventos.md`, 3 a 7 |
| **1** | Árvore em abas, variações das 3 habilidades, Caminhos Procissão, Pira e Mão Fria; Frio e Fogo; crítico; brasa e geada; Cova antiga; **a Pá, segunda arma**; save 4 | **1** | Fogueira, Fila gelada, Coveiro | Critérios 1 a 6, 23 e 30 |
| **G2, E2** | Tramas; Nevão e Queimada | – | | Lá |
| **2** | Poderes, livro, tinta, extras; **Tenebrário**; Sopro, Vela posta, Apagar; Congelamento, Sangramento, Atordoamento; **a 1ª Ultimate: Ofício de trevas** | **2** | Ofício, Lâmina de gelo, Ossada | Critérios 7 a 10, 16 e 34 |
| **R1** | Casa grande | – | | Lá |
| **E3** | Romaria, Cheia, Sinos; Raio e Molhado; Corrente, Alcunha | **3** | Trovoada | `eventos.md`, 8 |
| **3** | Inverno 1 a 3, nível 30; atributos, anéis, amuleto; 4ª habilidade; **Foice**; Caminho do Silêncio, Mortalha, Pegada fria; Noite branca; eles contra ele | **4** | Ceifeiro | Critérios 11, 12, 18 a 20, 28, 29, 31, 32 |
| **E4, R2** | Muro, Cadernos; as casas mudam | – | | Lá |
| **4a** | **Varinha** e **Grimório**, com o segundo corpo; Mandador, Ceifa, Cabido; Caminho do Abade; selo e conjuntos | **5** | Mestre dos mortos, Três trovões, Vigília, Vapor | Critérios 21 e 22 |
| **4b** | **Grimório dos gritos** (outra capa); Podridão; Vala, Bolor, Vala comum; Caminho da Cova Rasa; linha Da Cova | **5** | Fogo-fátuo | |
| **R3, 5** | A Lapa; Vigílias. As três de mão esquerda (**Rolo, Candeia, Relicário**), para usar com a Varinha; Estilhaço, Tirar o calor, Costelas | **6** | Atirador | Critérios 13 e 14 |
| **R4, 6, R6** | **Foice de corrente**; Serra; Inverno 4 a 6, Necrológio, arca. Mó, Chão de vidro, Rasto; o gigante do Ossário | **7** | Vidro | Critérios 15 a 17 |
| **7** | **Varinha de três pontas**; Cinza, De cova a cova, Calar; Dia de ira | **8** | Cego, Vala de peste | |
| **C2** | O Cavaleiro da Morte, completo pelo molde | **C2** | As dele | `conferir.py capitao` diz que não falta nada |
| **C3** | Bruxa do Fogo, Clérigo Sombrio, Bruxa das Águas, Caçador Sombrio, uma por vez | **C3** | | Igual |

**A build joga-se na sua fatia com o núcleo dela** (campo `nucleo`: o Caminho e duas ou três habilidades), em 3 espaços. A Ultimate, os conjuntos e as peças únicas que ela traz no `builds.json` são a forma final, do nível 30, e chegam nas levas seguintes.
**Segunda arma já na fatia 1:** sim, a Pá. O modelo está no jogo, usa a pega que existe, e só pede dados e o efeito do corpo desenterrado.
**Porque a Foice vem antes da Varinha e do Grimório:** já está em modelo e usa a pega que existe. Os outros dois pedem desenho aprovado, cinco ações novas e o segundo corpo. Se o desenho sair cedo, o Grimório pode adiantar-se: enquanto as ações dele não chegam, bate com a `order`.
**Armas fechadas pelo usuário em 2026-12-25:** cada classe usa só as suas quatro. A lista está em [armas.md](livro/armas.md). A Matraca e a Raspadeira saíram.
**Se apertar, corte:** a linha Da Cova, a variação dobrada, o Grau 4, dois conjuntos, a arca, as levas 7 e 8. **Não corte:** fatia 0, E1, Caminhos, o livro que guarda poder, trocar de graça, a primeira Ultimate, os Invernos 1 a 3.

### 6.2 Animações e peso
Só ações que já existem, nos modelos que já existem. Mira, interrupção e recusa são as de hoje.
| O quê | Animação | Vale em | Desenhos a mais no pior quadro |
|---|---|---|---|
| Avançar, Estalar, Pira e Variações | `cast` ritmo 1,4 | 0,50 s | 0 (efeitos de hoje) |
| Sopro, Mortalha | `cast` ritmo 1,4 | 0,50 s | 1 cone; 1 anel |
| Cortejo, Vala | `summon` ritmo 1,6 | 0,79 s | Vala: 1 (disco e fendas numa malha, 600 triângulos) |
| Mão Fria, Terceira badalada | `attack` ritmo 1,25 | 0,27 s | 1: até 6 lâminas numa malha múltipla, 40 triângulos cada |
| Procissão, Osso que volta, Ossos teimosos | Lacaio: `spawn` | ao fim do `spawn` | 0: o corpo dá lugar ao lacaio |
| Crítico, Variações novas | As de hoje | igual | 0 a 1: número maior, brilho na mão |
| Arma de elemento | nenhuma | igual | 1, no cajado |
| Mangas de copista | Os gestos de erguer e colher, ritmo até 1,3 vez | mais cedo | 0 |
| Elementos | nenhuma | igual | Até 3: estados no corpo numa malha múltipla, ícones noutra, risco do raio |
| Abade | As do lacaio | 0,53 s | 8 a menos (4 figuras a menos) |
| Cova Rasa, Brasa funda | nenhuma | a cada 0,5 s | 1: todos os discos numa malha múltipla |
| Silêncio | Sair: `spawn` em ritmo 2. Voltar: o afundar de hoje | 1,5 s | Até 14 a menos em luta |

- O pior quadro medido tem 120 desenhos e 204 mil triângulos; tudo isto junto soma 9 desenhos e uns 3 mil triângulos, e um evento até 6 e 6 mil: 135 e 213 mil. Cabe no medido; na conta do `gdd.md` (144 e 247 mil), não: medir a cada fatia e, se passar, 7 inimigos.
- **Página:** efeito, ícone e tela são desenhados por código; som novo sai de `sons.py`. Até +0,3 MB na fatia 1 e +1 MB no total: de 45,6 para 46,6 de 50. Kits 4 a 6 só depois do Venâncio leve.
- Efeito novo entra em `Efeitos.ensaiar()` e tela nova em `Hud.telas()`, senão volta o engasgo.
- **Elementos:** forma e cor saem de `elementos.json`, sobre as nuvens e brilhos de `arte/efeitos.gd`. Um material só para todos os estados, com a forma num atlas desenhado por código. Até 8 pessoas com estado e 4 riscos de raio. Cinco sons curtos de `sons.py`, dentro dos +0,3 MB.
- Vigília: usa `pedreiro` e os blocos de hoje, até 45 desenhos e 45 mil triângulos. Uma região viva por vez.

### 6.3 Dados
Tudo em `livro/dados/`. O Programador copia para `projeto/dados/` só o que a fatia usa; `conta` nunca vai para o jogo.

### 6.4 Save
**Fatia 0:** versão 3, como em `expansao.md`, 4: herói de um lado, mundo do outro. Depois dela:
1. **3 para 4, na fatia 1:** `pontos += soma(graus − 1) + soma(treinos)`; `graus` e `treinos` saem; `nos = {}` e `espacos` = as três de hoje. A primeira abertura mostra "A página está em branco: N pontos" e leva à árvore. Quem fechar sem gastar joga normalmente.
2. **Daí em diante, só campos novos com valor padrão**, sem outra versão:

| Fica no herói | Fica no mundo |
|---|---|
| `nos`, `espacos`; `livro`, `tinta`; `contas_ganhas`; `nomes_de` (cidades que já deram calor e ponto); `inverno_aberto`; `degrau`, `recordes`; `necrologio`; `paginas_guardadas`; `escolhas_devidas`; `rubricas` (habilidade de cada uma), `cartoes` (atributo escolhido em cada nível), `joias`, `bolsa_de_joias`, `emenda`, `variacoes_dobradas`, `ultimate`, `barra`, `grau_4` | `dificuldade` = Inverno; `rol`; guerra e eventos (`resistencia.md`, 10; `eventos.md`, 8) |

3. Peça antiga sem os campos novos: família de hoje, `sorte` 1,0, sem poder, sem `atributo`, `iluminada` 0. Peça nova de nível 4 ou mais guarda `atributo` (qual e quanto); arma guarda `elemento`, `osso` se faltar. Nenhum número dela muda.
4. Vale já tomado: `inverno_aberto` 1, `contas_ganhas` = conquistas, e na fatia 2 uma escolha de poder por cidade.
5. Nó, poder ou família desconhecidos: o ponto volta, a peça fica sem poder ou vai para a lista guardada.

Teste: `salvo_v2_vale_zerado.json` (nível 7, 6 pontos, 3 peças, vale tomado) passa por 3 e 4 e abre com 6 pontos, as 3 peças e as 3 cidades.

### 6.5 No código
- Nó, poder e Necrológio são **fontes** da conta única (passo 4). A conta tem as **quatro partes** do livro (`livro/combate.md`) desde a fatia 0: cada fonte diz em que parte soma, parte vazia vale 1. Na 0 só o primeiro tem número, com os treinos de hoje dentro, e o resultado sai igual ao de `Heroi` agora, inteiro a inteiro. Os tetos se conferem no fim de cada grupo.
- **Elemento** viaja com o golpe: `apanhar(dano, quem)` ganha um terceiro campo, `osso` se ninguém disser. A pessoa guarda até três estados, o tempo que falta e se está molhada; Lentidão usa o mesmo "lento" das Variações.
- Variação, nó de regra, Caminho, poder e regra de Vigília passam pelo mesmo leitor de efeitos (seção 7.2). O jogo de hoje é o caso sem nenhum ligado.
- `Conquista` usa n (cidades já tomadas alguma vez **neste** nível do Inverno, mesmo que tenham caído); o herói usa `contas_ganhas`. Quem é dono da cidade agora é um terceiro campo. Hoje são um só: separar no primeiro passo da G1.
- Trocar Caminho, raspar e mudar de Inverno: recusado em luta, dobre, atividade ou com uma marcha a 45 m.

### 6.6 Carregar por partes
A página tem 45,8 MB de 50. Com armas, linhas e classes, não cabe tudo.
1. **Um corpo, uma classe:** só se abre o modelo da classe escolhida, da arma vestida e das peças vestidas. Troca na bolsa carrega uma e solta a outra.
2. **Pacotes:** base (código, tela, sons, vale, Necromante), um por classe, um por região. Cada um com `id`, tamanho e o que contém, numa lista.
3. **O painel de hoje é uma página só, sem rede.** Enquanto for assim, só entra o que couber em 50 MB: base e uma classe. Com o jogo no site, os pacotes baixam quando a classe é escolhida. **Falta testar** se o Godot abre pacote baixado na versão de um só fio.
4. **Fatia 0 prepara:** toda figura pedida por `id` à lista, nunca por caminho fixo; soltar o que saiu; aquecimento só do que vai aparecer; som e efeito pelo mesmo caminho. Sem isso, cada leva custa refazer.
5. O save não guarda pacote: classe que não abriu fica à espera, sem perder o herói.

## 7. Espaço para crescer
O caminho técnico está em `expansao.md`. Aqui, o que o desenho garante.

### 7.1 O que é de todos e o que é do necromante
| Sistema | De todas as classes | Só do necromante |
|---|---|---|
| Página | A tela, as regras de ponto, a barra da Ultimate, as passivas do Tronco; escolhas grandes | As 6 escolas, 24 habilidades, 6 Ultimates, 6 Caminhos |
| Peças | Encaixes, raridade, sorte, tinta, scriptorium; arma de elemento, resistências; 15 extras | Famílias; os 4 extras de lacaio, dízimo e colheita |
| Poderes | 11, em `dados/comum/` | 49 |
| Elementos | Os seis, os dez estados, reações, Rubricas, quem é fraco a quê | Só qual Caminho nasce com qual |
| Atributos e joias | Os 4, o crítico, os espaços. Cada classe só diz o principal | Os 9 conjuntos: classe nova traz os dela |
| Mundo | Cidades, Inverno, Vigílias, Rol, chefes; Necrológio: Capítulo e Enfermaria | Necrológio: Coro e Cinzas |

**Regra (Diretor): toda classe comanda os mortos, cada uma do seu jeito**, porque tomar cidade exige lacaio. Lenha, dobre, anta e ossário valem para todas sem exceção escrita.
**Classe nova** = uma pasta em `livro/dados/`. Nada do que é das outras muda.
A peça só cai com linha que a classe usa.

As seis classes, com as armas de cada uma, o que falta em cada uma e o molde de classe nova, estão em `livro/classes.md`.

### 7.2 Efeito é feito de peças
Um poder é uma linha: `quando` (gatilho), `se` (condição), `faz` (efeitos), `limite`. São **nomes de uma lista fechada, com números**: sem conta, sem aninhar, sem linguagem dentro do JSON. Cada nome é uma função registrada.
**Poder novo só com peças que existem não pede código.** Peça nova é uma função, e passa a servir a tudo. Só se escreve a que a fatia usa.

A lista fechada, com a leva em que cada nome passa a ser preciso, é `livro/dados/comum/jogo/vocabulario.json`. Uma peça única pode pedir função própria: campo `funcao`.

- **Caminhos** guardam os números em `votos`. Três pedem função própria: Pira (`gasta_corpo`), Mão Fria (`lamina`) e Silêncio (`guarda_no_livro`). Depois de feitas, valem para qualquer poder.
- **Contra laço sem fim:** efeito nascido de efeito não dispara outro, salvo o que `saltos` permite.
- **Texto da tela** sai de um molde por poder, com o número do sorteio no lugar. Ninguém escreve número à mão.
- Um teste lê todos os dados: nome desconhecido em `quando`, `se` ou `faz` é falha, com a linha.

### 7.3 Listas que crescem
| Lista | Onde | Para acrescentar |
|---|---|---|
| Regra de Vigília | `vigilias.json`, `regras` | Uma linha: `lado`, `desde_degrau`, `fere`, `nunca_com` e o efeito |
| Chefe | `vigilias.json`, `chefes` | Uma linha: tipo que existe em `rpg.json`, `desde_degrau`, `truque`, `poderes` |
| Sala e tema | `vigilias.json`, `moldes`, `temas` | Molde de sala e cor; o sorteio pega sozinho |
| Calabouço de outro tipo (mina, gruta, cripta) | `expansao.md`, 4 | Uma região pequena com `regras_extras` da mesma lista |
| Elemento, combinação | `elementos.json` | Uma linha; forma nova pede um desenho no atlas |
| Inverno | `invernos.json` | Um valor a mais em cada lista |
| Região, cidade, lugar, inimigo | Como em `expansao.md`, 1 e 4 | |

O sorteio guarda sempre o `id`, nunca a posição: acrescentar não muda save nem página já sorteada. Tirar da lista é `fora: true`, sem apagar.

### 7.4 O que mudaria com 2 a 4 jogadores (só marcado; nada se constrói agora)
`expansao.md` propõe 2 primeiro, e 3 ou 4 só depois de medir. Os números são ponto de partida.
| Regra | Sozinho | Em grupo |
|---|---|---|
| **Medida de cada um** | A vida é um número | A vida do inimigo é uma **barra só, de 0 a 100%**. O golpe de cada um tira a parte que tiraria no jogo **dele**, com a F e o Inverno dele; o golpe que leva também vem na medida dele. Nível 5 e nível 30 jogam juntos, e ninguém carrega ninguém |
| **Tamanho do grupo** | × 1 | A barra vale × 1,7, 2,3 e 2,8 com 2, 3 e 4. Mesma quantidade de gente, por causa do teto de 8 |
| **Prêmio** | Cai no chão, dele | **Por pessoa**, no nível de cada um: cada um vê e pega só o seu; tinta e experiência inteiras para todos a até 30 m |
| **Bônus de grupo** | | +10% de experiência no grupo; a até 30 m de um companheiro, 15%. Só experiência: peça a mais obrigaria a jogar junto |
| **De quem é o mundo** | Dele | De **quem convidou**. O jogo propõe o de **quem está mais atrás na história**, e diz por quê |
| **Quem conquista a cidade** | Ele | O dono do mundo. Quem ajudou e ainda não a tem leva peça, experiência, tarefa do Rol e um **caminho aberto**: no mundo dele, essa cidade começa com metade dos quarteirões tomados. Conta, ponto e escolha, só na dele |
| **O que é do mundo** | | Cidades, preparo, chefes, tramas, levas e eventos: os do dono. Só vida e dano são de cada um |
| **Exército** | Até 7 | O teto de figuras é do quadro e se reparte; conta que sobra vira +8% por lacaio, como hoje. O Comando de cada um só vale para os seus |
| **Corpo** | Dele | De quem usar primeiro; o que alguém está usando fica reservado |
| **Vulnerável** | Aberto por ele | Aberto por um, serve a todos: é o que faz builds diferentes se ajudarem. O crítico é de cada um |
| **Dobre** | Lacaios dele | Somam os de todos |
| **Quem eles atacam** | Até 3, ou 4 sem lacaio | O limite é por jogador, dentro dos 8 |
| **Morte** | Volta ao marco | Um companheiro levanta em 3 s; caem todos, voltam ao marco |
| **Mapa, bolsa, Página** | Param o jogo | Não param |
| **Vigília** | 3 quedas; degrau dele | 3 do grupo; cada um no **seu** degrau, até o maior que tem aberto |

Para não doer depois, desde a fatia 0: conta, prêmio e efeito **têm dono**, e nenhum efeito pergunta "o jogador", pergunta "o dono". E o golpe chega ao inimigo como **parte da vida**, calculada na conta do dono: sozinho, dá o mesmo número de hoje.

## 8. Critérios (sim ou não)
1. Cada aba da árvore aparece deitada em 1280 × 720 sem rolar, e todo nó tem 84 de lado ou mais.
2. Tocar num nó não gasta ponto; só o botão Escrever gasta, e nó sem requisito diz o que falta.
3. Só um Caminho e só uma variação por habilidade ficam escritos ao mesmo tempo; duas, só na habilidade escolhida no nível 20 ou 30.
4. Raspar a página num marco devolve todos os pontos, sem custo, quantas vezes se queira.
5. No nível 5, com 4 pontos e nenhuma peça, os Caminhos Procissão, Pira e Mão Fria podem ser escritos, e cada um muda o que um botão faz ou deixa de fazer.
6. O save de versão 2 do teste abre com nível, peças, cidades e pontos certos, e a cópia dele existe.
7. Duas peças de mesmo nível, encaixe e raridade podem ter números diferentes, e a tela mostra a faixa de cada linha.
8. Raspar uma peça com poder a põe no livro, e ela pode ser inscrita em outra peça do tipo certo sem sumir do livro.
9. A comparação mostra Golpe, Habilidade, Exército e Aguenta, e vestir a peça muda a ficha exatamente nesses valores.
10. O piloto fecha o vale com cada build disponível, dentro das metas da seção 5.4, e a linha de base não sai dos 3 pontos.
11. Tomadas as três cidades do vale ao mesmo tempo, uma vez, abre-se o Inverno no nível 1, Geada; as cidades voltam a ser livres e nível, peças, livro, tinta e contas ficam.
12. Repetir a conquista noutro nível do Inverno, ou reconquistar uma cidade que caiu, não dá de novo ponto, calor permanente nem conta.
13. Uma Vigília vai da porta ao prêmio em 3 a 5 min com o piloto mediano, e valem as regras mostradas na escolha.
14. Das três páginas oferecidas, pelo menos uma não tem regra que fere o Caminho atual.
15. Com qualquer build, nunca há mais de 8 inimigos, 7 lacaios e 3 corpos, 150 desenhos e 250 mil triângulos; nenhum sombreador é montado durante a luta; a página fica em até 50 MB.
16. Um poder de teste, escrito só em dados com peças existentes, funciona e aparece na tela sem mudar código.
17. Uma classe de teste, só em dados, com o corpo do Venâncio, 1 escola e 1 Caminho, abre a Página dela e não recebe peça de outra classe.
18. Com tudo em 10, sem joia e com peças até o nível 3, `Heroi` dá os mesmos números de hoje, inteiro a inteiro, do nível 1 ao 9.
19. Do nível 1 ao 30, todo ponto escreve regra, Variação, habilidade ou um passo que muda um dos quatro números, e a cada 5 níveis, do 10 em diante, há um cartão de escolha.
20. A ficha mostra as quatro partes, e multiplicá-los à mão dá o dano que aparece. Em 200 golpes, o crítico sai entre metade e uma vez e meia do esperado.
21. Quatro joias de conjunto ficam entre 95 e 110% de quatro avulsas do mesmo nível, e 2 e 2 funciona.
22. Juntar 3 peças nunca apaga um poder que não esteja no livro, e nunca aceita peça vestida ou travada.
23. Sem Caminho, Rubrica nem arma de elemento, todo dano é osso e a linha de base do vale sai igual à de antes.
24. Trocar a Rubrica do Estalar muda o que se vê acontecer aos inimigos, sem trocar Caminho nem nó.
25. Numa foto em cinza, sem cor, distinguem-se os elementos pela forma, e nenhum se confunde com aviso inimigo.
26. Ninguém é imune: qualquer inimigo leva pelo menos 80% do dano comum e recebe o estado; no chefe, o que trava enche a barra.
27. Gelar e depois Estalar quebra o gelo; molhado leva dois saltos de raio; nenhuma combinação acende outra.
28. Toda peça de nível 4 a 6 mostra, logo abaixo da linha fixa, um dos dois atributos do seu encaixe com a faixa; nenhuma de nível 1 a 3 mostra.
29. Vestir uma peça com atributo muda os quatro números exatamente no que a comparação mostrou, e a tela avisa quando se ganha ou se perde um limiar.
30. Com o báculo de brasa na mão, a cabeça do cajado tem chama, o golpe comum acende gente, e o Estalar continua de osso; tomada a 1ª cidade, o jogador escolhe entre brasa e geada.
31. A ficha mostra as resistências numa linha só, com fogo, luz e raio no máximo; cada uma reduz algo que existe no jogo, e nenhuma, no teto, zera um golpe.
32. Nenhuma peça mostra mais de 6 linhas, e só sai nela o que `pecas.json` permite.
33. Aproveitar um estado dá crítico certo, uma vez a cada 4 s por pessoa, e a tela mostra quem produziu e quem aproveitou.
34. A Ultimate enche em 30 a 90 s de luta, tem botão maior que os outros, e nenhum uso tira mais de 25% da vida de um chefe.
35. Trocar o báculo pela Pá muda ritmo, alcance e número de pessoas atingidas, e o piloto percebe as três.
36. `python3 livro/conferir.py` termina sem erro, e nenhum número de regra está no código.

## 9. Riscos
- **Coisa demais na ficha.** Atributos, grupos, joias e conjuntos chegam em duas fatias, nunca juntos, e nada disso existe antes do nível 10. Se o usuário não souber dizer para que serve um atributo, ele sai da tela e fica só o limiar.
- **Duas curvas ao mesmo tempo:** os atributos e o Inverno nascem na mesma fatia. Medir primeiro sem atributos, depois com, e só então fixar a tabela do Inverno.
- **Linha de peça que ninguém lê.** Seis linhas é o teto. Se o jogador só olhar a seta, as resistências saem das pernas e ficam em peito, pés e anéis.
- **Elemento que só muda a cor.** Se numa partida o usuário não notar diferença entre dois, um deles sai. Podridão é o mais fácil de cortar.
- **Tela cheia.** Um estado por pessoa é o que segura; se ainda pesar no celular, some o efeito no corpo e fica o ícone.
- **As contas da seção 5 são modelo.** Silêncio e Cova Rasa são as menos certas; por isso ficam na fatia 4, depois de o piloto saber medir builds.
- **O mediano já cai menos do que a meta** (0,3 a 0,4 por vale). Build boa alivia mais: se o vale virar passeio, o aperto vai para o Inverno, não para as cidades de hoje, por causa do iniciante.
- **Mão Fria contra a linha:** se o piloto a vencer de longe sem risco, a linha avança 2 m contra quem a acerta três vezes de fora.
- **Conteúdo repetido:** com três corpos na vila, o Inverno vive das regras e das builds. A primeira leva do Estúdio de Personagens rende mais aqui do que em qualquer outro lugar.
- **Leitor de efeitos grande cedo demais:** na fatia 1 ele faz só o que as três builds pedem.
- **Muita coisa para escolher.** 24 habilidades assustam. O filtro, as builds prontas e o Provar são parte da fatia, não enfeite.
- **As levas são do papel.** Se uma habilidade não se sente diferente quando jogada, sai do livro, e não vira a próxima.
- **A pior combinação passa do teto** (`livro/combate.md`). O piloto joga-a na fatia 3, antes de haver conjuntos.
