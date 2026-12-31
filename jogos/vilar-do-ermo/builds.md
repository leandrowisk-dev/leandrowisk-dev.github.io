# Vilar do Ermo: o jogo depois de zerar, e a ordem de construir

Desenho de 2026-12-24, refeito em 2026-12-25 com a ordem e os nomes de `revisao/plano.md`. Só a etapa 1 está em construção. **O que é do jogador** (classes, armas, armaduras, joias, atributos, elementos, árvore, combate, builds) **mudou para o [livro](livro/LEIA.md).** Aqui ficam o Tormento, as Masmorras de Pesadelo, as etapas, o save e o espaço para crescer. Os números das seções não mudaram, porque outros documentos apontam para eles.

| Seção antiga | Agora |
|---|---|
| 1, Árvore; 1.6, nível a nível | [arvore.md](livro/arvore.md) |
| 2.1 a 2.4, peças, lendários, Ferreiro, comparar | [equipamentos.md](livro/equipamentos.md), [lendarios-e-ultimate.md](livro/lendarios-e-ultimate.md) |
| 2.5, Atributos | [atributos.md](livro/atributos.md) |
| 2.6 e 2.7, Joias. Os conjuntos de joia saíram | [joias.md](livro/joias.md) |
| 2.8, Elementos | [elementos.md](livro/elementos.md) |
| 2.9, Elemento nas peças | [armas.md](livro/armas.md) e [elementos.md](livro/elementos.md). Os pares saíram |
| 3, Builds, e quem brilha em que cidade | [arvore.md](livro/arvore.md) e [combate.md](livro/combate.md) |
| 5.1 a 5.3, a conta e os tetos | [combate.md](livro/combate.md) |
| 6.3, os blocos de dados | `livro/dados/`, um arquivo por assunto |

**Decisões que mudaram**
1. **Vida e mana são duas barras.** Usar habilidade não tira vida; a vida só volta com poção ou com atributo de cura.
2. **O exército ergue-se sozinho.** Avançar é a única ordem à mão.
3. **Quatro habilidades** (a 4ª abre no nível 5) e a Ultimate, em botão próprio, com recarga de 60 s que nada encurta.
4. **Um visual por peça.** O que sobe é o Poder, de 10 a 60. Quatro raridades e o Único.
5. **Um só tipo de conjunto:** três peças da mesma armadura. Conjuntos de joia e a quarta joia saíram.
6. A árvore tem 6 escolas em abas, 24 habilidades e 6 Ultimates.
7. A conta de dano tem quatro partes, e o Nível de mestre à parte.
8. As curas de graça do vale saem na B1a, todas no mesmo passo.

## 0. O que vem do gênero
**Aviso:** a rede daqui bloqueia os sites. Os fatos vêm de **resumos de busca**; nenhuma página foi aberta inteira. Onde as fontes discordam, está dito.

| Diablo IV hoje | Fonte | O que virou aqui (escolha nossa) |
|---|---|---|
| Árvore refeita em abril de 2026: passivos saíram dela, e cada habilidade tem ramos próprios | [Xbox](https://news.xbox.com/en-us/2026/04/22/diablo-4-skill-tree-overhaul/), [Icy Veins](https://www.icy-veins.com/d4/news/diablo-4-skill-tree-rework-deepens-buildcraft-like-never-before/) | Cada habilidade tem 3 **Variações** que se excluem. Mantivemos passivos |
| Passiva-chave no fim da árvore, só uma (modelo anterior; [uma fonte](https://www.diablobytes.com/diablo-iv/guides/skill-tree-rework/) diz que saíram) | [Sportskeeda](https://www.sportskeeda.com/mmo/all-diablo-4-necromancer-key-passives-explained) | **Especialização**, no meio da árvore e não no fim, para a build nascer cedo |
| Livro dos Mortos: escolher o tipo de lacaio ou **sacrificá-lo** por um bônus permanente | [Maxroll](https://maxroll.gg/d4/resources/necromancer-book-of-the-dead), [Ginx](https://www.ginx.tv/en/necromancer-book-of-the-dead) | Especializações Abade (poucos e grandes) e Silêncio (nenhum em campo) |
| Lacaios passam para dentro da árvore em 2026 | [PC Gamer](https://www.pcgamer.com/games/rpg/diablo-4-lord-of-hatred-has-a-special-gift-for-necromancers-who-want-to-be-surrounded-by-28-skeletons-and-druids-who-hate-being-bears/) | Um livro só, sem segunda tela |
| Desfazer peça lendária guarda o poder no Códice, reutilizável | [Icy Veins](https://www.icy-veins.com/d4/guides/legendary-aspects-codex-of-power-guide/), [PC Gamer](https://www.pcgamer.com/diablo-4-legendary-crafting) | Desmanchar passa o poder para o **Livro de poderes** |
| Têmpera deixou de ser sorteio; aprimorar melhora a qualidade (2.5). Outra fonte descreve de outro jeito | [Blizzard](https://news.blizzard.com/en-us/article/24242857), [Icy Veins](https://icy-veins.com/d4/news/diablo-4-devs-explain-why-tempering-and-masterworking-changed/) | **Trocar linha** escolhe a linha; **Melhorar** nunca falha |
| Tormento vai a 12 níveis e abre pelo Fosso (o degrau exigido varia por fonte) | [GamesRadar](https://www.gamesradar.com/games/diablo/its-going-to-be-really-f-ing-hard-diablo-4-is-getting-8-new-difficulty-tiers-in-lord-of-hatred-because-blizzard-wants-op-builds-to-actually-have-to-try/), [Mobalytics](https://mobalytics.gg/diablo-4/guides/endgame-torment-progression-guide) | Tormento 1 a 6, aberto por Masmorra ou pelo vale |
| Masmorra do Pesadelo: regras boas e ruins num sigilo | [Mobalytics](https://mobalytics.gg/diablo-4/guides/nightmare-dungeons) | O mesmo nome: 1 regra boa e 1 a 3 ruins, escolhida entre 3 páginas |
| Planos de Guerra: o jogador monta a própria lista de atividades | [Icy Veins](https://www.icy-veins.com/d4/guides/war-plans-overview/) | As **missões do Tormento**, 5 em qualquer ordem |
| Tabuleiro de paragon: nós comuns, raros e um lendário por tabuleiro | [Maxroll](https://maxroll.gg/d4/resources/paragon-boards) | **Nível de mestre:** 2 páginas de 5 × 5 |
| Quatro atributos comuns, um principal por classe; as fontes discordam do que cada um dá em cada classe | [Sportskeeda](https://www.sportskeeda.com/esports/diablo-4-primary-stats-effects-every-class-explained), [Blizzard Watch](https://blizzardwatch.com/2023/06/06/core-stats-diablo-4/) | **Força, Inteligência, Comando e Vitalidade**. Só o principal da classe sobe sozinho |
| Dano soma dentro de um grupo e multiplica entre grupos | Resumo do Diretor, sem página para citar | Quatro partes à vista, com teto (`livro/combate.md`) |
| Talismã: um selo abre espaços de amuleto, com bônus de conjunto | [Icy Veins](https://www.icy-veins.com/d4/guides/talisman-system-overview/), [Blizzard Watch](https://blizzardwatch.com/2026/04/29/use-seals-charms-diablo-4s-new-talisman-system/) | Não usamos. Ficam 2 anéis e 1 amuleto |
| Cubo: três peças viram uma | [Grindout](https://grindout.com/diablo-4/guides/talismans), só para selos | Adiado, até sobrar item |
| Crítica: depois do nível 30 a 40 sobram pontos sem escolha interessante | Forbes, lida pelo Diretor; não a achei na minha busca. Queixa parecida: [Den of Geek](https://www.denofgeek.com/games/diablo-4-skil-tree-update-patch-notes/) | Tabela do nível 1 ao 30 (1.6) |
| Dano físico de um lado; fogo, raio, frio, veneno do outro, com uma resistência para cada um | [Sportskeeda](https://www.sportskeeda.com/mmo/what-physical-non-physical-damage-diablo-4), [resistências](https://sportskeeda.com/mmo/how-elemental-resistance-work-diablo-4) | **Elementos** com estado próprio. Resistência só ao que alguém usa contra ele |
| Cada encaixe tem um bônus de nascença e a sua lista de sorteio: bota mexe em movimento, arma em dano, joia em resistência. Raro com 1 de nascença e 2 a 4 sorteados, conforme a fonte | [Game8](https://game8.co/games/Diablo-4/archives/415776), [Maxroll](https://maxroll.gg/d4/resources/equipment), [Segmentnext](https://segmentnext.com/diablo-4/mechanics/item-affixes); a esquiva da bota e a resistência a um elemento, do Diretor | Cada encaixe tem a sua lista de linhas |
| Grupo: cada um vê vida e dano na própria medida; saque individual; quem está mais atrás na história deve convidar | [Windows Central](https://www.windowscentral.com/gaming/diablo-4-dev-sheds-light-on-campaign-co-op-progression-party-scaling), [GamesRadar](https://www.gamesradar.com/diablo-4-lead-clarifies-how-campaign-co-op-progress-will-work), [Maxroll](https://maxroll.gg/d4/resources/multiplayer) | Seção 7.4 |
| Necromante do Diablo IV: osso, sangue, treva, mortos; arma define o ritmo do golpe | [Wowhead](https://cn.wowhead.com/diablo-4/cn/guide/classes/necromancer/overview), [GGRecon](https://www.ggrecon.com/guides/diablo-4-necromancer-skills/), [Sportskeeda](https://www.sportskeeda.com/mmo/best-two-handed-scythes-diablo-4) | 6 escolas da **nossa** história: mortos, osso, cova, frio, brasa, ladainha. Sem sangue |
| Bônus por tipo de arma | [Icy Veins](https://icy-veins.com/d4/news/weapon-changes-in-diablo-4-season-5) | O tipo muda o **golpe**, e não um número |
| Cada arma tem o seu golpe de base, e troca-se de arma na luta | [PoE2 Wiki](https://www.poe2wiki.net/wiki/Default_attack), [Maxroll](https://maxroll.gg/poe2/resources/weapon-swap-mechanics) | Golpe por arma, sim; troca na luta, não: falta botão no polegar |
| No celular: 1 golpe e 4 habilidades | [Blizzard](https://news.blizzard.com/en-us/article/23572633/character-and-skill-progression-in-diablo-immortal), [TecMundo](https://www.tecmundo.com.br/voxel/239873-diablo-immortal-veja-classes-skills.htm) | 3 habilidades, 4 desde o nível 5, mais a Ultimate |
| Ultimate: no Immortal, carrega batendo; no IV, tem recarga longa | [Game8](https://game8.co/games/Diablo-Immortal/archives/377352) | A do IV: 60 s, botão próprio |
| 4 cargas de poção de 35%, uma volta a cada 30 s; esquiva a cada 5 s; mana sobe sozinha e batendo | As fontes estão em `revisao/` | O mesmo, com esses números (`livro/atributos.md`) |
| 5 classes com 3 especializações cada | [Maxroll](https://maxroll.gg/last-epoch/resources/class-and-mastery-introductions) | 6 classes, com especializações na árvore |
| Pacotes de conteúdo carregados à parte | [Godot](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_pcks.html), [fórum](https://forum.godotengine.org/t/lazy-loading-scenes-resources-from-a-server/47301) | Seção 6.6 |

## 4. Depois de zerar
**Por que voltar:** build nova para provar, poder que falta, Tormento mais fundo, degrau mais fundo, e um mundo que não para: **vagas** de gente nova, **eventos** que mudam a cara do mapa e **Cadernos**, a nossa temporada (`eventos.md`). A campanha acaba; a guerra, não. **Na história:** é sempre o **mesmo Inverno, que não acaba**. Ele torna a abrir o livro na primeira folha e relê: as casas estão outra vez de pé,
com as mesmas pessoas e os mesmos chefes, com mais medo e mais preparo. Nunca chega a primavera, e ninguém envelhece. **O que a pena já escreveu fica:** o que ele ganhou, e o nome de quem o deu.

### 4.1 Ciclo
| Tempo | O que se faz |
|---|---|
| 4 min | Uma **Masmorra de Pesadelo**, um evento grande, ou 1 a 2 quarteirões |
| 20 min | O vale num nível do **Tormento**, com as missões dele |
| 1 h | Um nível do Tormento vencido: 2 vales e 5 Masmorras, 3 a 6 níveis |
| 5 a 6 h | Nível 30, com a build inteira (previsão) |
| 2 a 3 h | Um **Caderno** vira: outra regra do mundo, outro evento em alta |
| Depois | Nível de mestre, Masmorra sem fundo e vagas que pesam sempre mais |

### 4.2 O Tormento, em seis níveis
**Na tela: "Tormento 3".** `resistencia.md` e `eventos.md` ainda lhe chamam "Inverno 3": é o mesmo. O nome não muda mapa nem tempo. O livro diz uma frase quando cada um abre:
| Tormento | O livro diz |
|---|---|
| **1** | "A água da pia amanheceu dura. A vila ainda tem lenha." |
| **2** | "Já não se passa para o outro lado." |
| **3** | "Contei as chaminés acesas. São menos." |
| **4** | "Queimam as portas das casas vazias." |
| **5** | "As vésperas emendam nas matinas." |
| **6** | "O galo calou-se. Ninguém pergunta o dia." |

**Onde:** na estante do mosteiro, com o vale tomado. **Abre o seguinte:** ter as três cidades ao mesmo tempo, uma vez; ou vencer a Masmorra de degrau 3 × (número do nível); ou calar o vale uma vez (`resistencia.md`, 3.5). Ninguém é obrigado a subir: em cada nível as vagas continuam. Cidade que cai depois não fecha nada. Pode voltar a um mais baixo quando quiser.

**O 1, o 2 e o 3 estão no jogo com os números de `sem-fim.md` (secção 2) e de `tormento.json`, e abrem pelos degraus das Ondas; mudar de um para outro não mexe nas cidades.** A tabela e as regras abaixo são o desenho antigo, que fica para o 4 em diante.

| Tormento | Nível dele esperado | Vida deles | Dano nele | Dano no lacaio | Poder da peça | Raro / Lendário | Experiência | Entra |
|---|---|---|---|---|---|---|---|---|
| Vale, no Normal | 1 a 9 | 1 | 1 | 1 | 10 a 30 | 10 / 2% | 1 | |
| 1 | 9 a 15 | 1,9 | 1,1 | 1,5 | 40 | 14 / 3% | 1,3 | O preparo de n = 1 já na primeira cidade |
| 2 | 15 a 19 | 2,6 | 1,25 | 1,8 | 40 | 16 / 4% | 1,6 | Rezadeira em qualquer cidade |
| 3 | 19 a 23 | 3,3 | 1,4 | 2,1 | 50 | 18 / 5% | 1,9 | Chefes com o segundo truque |
| 4 | 23 a 26 | 3,8 | 1,55 | 2,5 | 50 | 20 / 6% | 2,2 | Dois grupos vizinhos acordam juntos |
| 5 | 26 a 30 | 4,8 | 1,75 | 2,8 | 60 | 22 / 8% | 2,6 | Dois ataques ao mesmo tempo, a segunda pequena |
| 6 | 30 | 5,5 | 1,9 | 3,0 | 60 | 24 / 10% | 3,0 | Um Capataz em todo grupo de 5 ou mais |

- **Dano nele:** multiplica o do Normal, que na B1a passou a 2 vezes o da ficha. Por isso a coluna desceu para metade: o Tormento 6 dá o mesmo dano que estava desenhado (3,8).
- **Conta:** multiplicador do Tormento sobre a F de sempre (0, 2, 4 na ordem prevista). A F não sobe; a coluna "Entra" soma com as de cima.
- **Mudar de Tormento** (pergunta antes): cidades, corrupção, lugares, guerra e hábito recomeçam. **Ficam:** a memória da Resistência, nível, árvore, peças, livro de poderes, ouro, Bênçãos, limite de lacaios e o Santuário do mosteiro, para onde ele vai com o exército.
- **Limite de lacaios** fica no herói: os 3 do vale são para sempre, mesmo que a cidade caia, e a reconquista não dá outro. Mais um no nível 12, 18 e 24; acima do teto de 7, cada um vale +8% de dano e vida do exército.
- **Expulsar** a gente de uma cidade e as velas da ermida dão vida máxima e ponto **só na primeira vez**. No Tormento, expulsar dá 30 × nível de ouro (escala antiga: refaz-se na etapa 3) e a F +1; tributo dá peças e guarda. Cidade expulsa não é retomada: na campanha, nunca; depois de zerar, por duas vagas, e a F +1 dura o mesmo. Senão a vida cresceria sem fim.
- **Missões do Tormento**, 5, uma peça Rara cada e, com as 5, um lendário à escolha entre 3: tomar uma cidade sem cair; cortar ou apagar um ataque; 3 lugares do campo; um chefe em 60 s ou menos; uma Masmorra com 2 regras ruins (até haver Masmorras: tomar as três cidades).

### 4.3 Masmorras de Pesadelo
**Onde:** na estante, **três páginas** à escolha, cada uma com chefe, regra boa e regras ruins à vista. Trocar as três: 5 de ouro (escala antiga: refaz-se na etapa 5, com as Masmorras). Sem chave para entrar.
**Motor:** o mesmo dos subterrâneos da Resistência, que nasce na Lapa (R3). Tema **cripta** desde o início; **gruta** e **adega** entram depois de vencida a casa.
**Como é:** uma região pequena (`expansao.md`, 4), 4 salas de 12 a 18 m e a do chefe. 6 a 8 pessoas por sala, 30 a 40 no total, 3 a 5 min. O exército entra.
**Morrer:** volta à porta da sala em 2 s, com três lacaios; na 3ª queda a página se fecha, sem perder nada. **Relógio:** nenhum; quem fecha em menos de 4 min sobe 2 degraus em vez de 1.
**Prêmio:** 3 peças (1 Rara), ouro 10 + 3 × degrau (escala antiga: idem), 1 lendário da lista do chefe em 35% das vezes, certa na 3ª vitória seguida.

**Degraus:** começa no 1; escolhe-se qualquer um até o maior aberto. O 3 vale o Tormento 1, o 6 o 2, até o 18 (Tormento 6), com o meio em linha reta. Do 19 em diante: vida × 1,06 e dano × 1,04 por degrau. Não tem fundo; a tela guarda o recorde por especialização.

| Regra ruim (1 até o degrau 5, 2 até o 11, 3 depois) | Regra boa (sempre 1) |
|---|---|
| **Duas portas:** entram dois grupos juntos (o teto de 8 vale) | **Covas abertas:** cada sala começa com 2 corpos |
| **Linha fechada:** uma linha de 5 guarda a passagem da 2ª sala | **Terra farta:** cada corpo dá o dobro de mana |
| **Boca que chama:** uma Rezadeira por sala | **Sino mudo:** ninguém chega depois |
| **Terra dura:** o corpo dura 8 s | **Osso velho:** o primeiro erguido de cada sala é de elite |
| **Noite curta:** a mais de 5 m de uma candeia, perde 1 de vida por segundo, nunca abaixo de 20% | **Página rica:** mais uma peça |
| **Pé firme:** ninguém tropeça nem é empurrado; atordoa-se à mesma | **Ouro solto:** ouro em dobro |
| **Vizinho em pranto:** cada queda dá 6% de dano aos outros por 6 s, até 5 vezes | |
| **Osso leve:** lacaios com −25% de vida e +20% de velocidade | |
| **Casa cheia:** 2 pessoas a mais por sala | |

Nunca saem juntas: Duas portas e Casa cheia; Terra dura e Covas abertas. Nenhuma regra proíbe uma especialização, e pelo menos uma das três páginas não tem regra que **fere** a atual:
Terra dura fere Pira e Cova Rasa; Osso leve e Boca que chama, Procissão e Abade; Noite curta, Mão Fria; Pé firme e Vizinho em pranto, Silêncio.

### 4.4 Chefes
Os quatro que existem; os líderes das casas da Resistência entram na lista depois de vencidos. Cada um entrega mais um tipo de poder: é o motivo de procurar aquele.
| Chefe | Segundo truque, do Tormento 3 (ou degrau 9) em diante | Poderes dele |
|---|---|---|
| **A Caseira** | Uma Vizinha corre para o ferro a cada 20 s; se chega, entra gente | Erguer, corpo que vira mana, Cortejo |
| **Estêvão e Constança Gil** | Com metade da vida, 4 dos deles formam linha por 12 s | Golpe, Sopro |
| **O Almotacé e o Cravo** | Ordem com 14 m, e 4 saem das portas atrás do Venâncio | Avançar, Mortalha |
| **Domingos** (só em Masmorra) | A tenaz prende também um lacaio; estouro a até 3 m o faz largar | Estalar, Vala, Morte |

Se a lista do chefe ainda não tem poder construída, sai qualquer uma. Reforço de truque entra nos 8 vivos: sem vaga, espera.

### 4.5 Nível de mestre (depois do nível 30)
- A cada 4.000 de experiência (+3% por ponto já ganho), 1 **ponto**. Máximo 50.
- **Duas páginas abertas** entre quatro. Cada uma é uma grade de **5 × 5**, célula de 100, entrando pela borda e seguindo para o lado, em cima ou embaixo.
- 20 células comuns: +1% (alternando os dois campos da página). 4 cantos: +3%. O **centro** muda uma regra.

| Página | Campos | Centro |
|---|---|---|
| **Coro** | dano e vida de lacaio | Com mais de 2 lacaios, a mana dos mortos também cura cada um em 3 de vida |
| **Cinzas** | habilidade, vida máxima | A cada 5 corpos gastos, a próxima habilidade sai sem custo e sem recarga |
| **Capítulo** | dano, dano em Vulneráveis | Derrubar quem está Vulnerável solta uma lâmina de 4 m para trás dele |
| **Enfermaria** | menos dano recebido (metade do valor), vida máxima | Ficar 4 s sem apanhar dá um escudo de 10% da vida |

Página cheia: 32% repartidos em dois campos, em conta própria `(1 + nível de mestre)`. Trocar é de graça no mosteiro. **Depois das 50**, a progressão é o degrau.

### 4.6 O que falta e é do Estúdio de Personagens (nada trava)
| Pedido | Para quê | Até lá |
|---|---|---|
| **[ESTÚDIO DE PERSONAGENS]** Venâncio leve, com as armaduras aprovadas | Libera uns 15 MB da página; 14 lacaios; é também a porta do multiplayer | Os modelos de hoje |
| **[ESTÚDIO DE PERSONAGENS]** Lacaio de elite (já é o nº 18) | Os três do Abade | Lacaio comum, escala 1,12 e risco mais forte |
| **[ESTÚDIO DE PERSONAGENS]** Alcaide e Corregedor (nº 38) | Chefes novos do Tormento 4 a 6 | Os quatro de hoje |
| **[ESTÚDIO DE PERSONAGENS]** Martim, Maria, Sancha (nº 1, 2 e 5) | Gente nova nas salas; quem ataca de longe aperta a Mão Fria | Elenco de hoje |
| **[ESTÚDIO DE PERSONAGENS]** Venâncio: gesto de lâmina, 0,30 s | Mão Fria | `attack` |

História conferida pelo Estúdio de Personagens em 2026-12-24: o inverno é um só e não acaba. Os textos dos seis níveis são daqui; o Roteirista pode trocá-los. A Vala se desenha com **fendas de luz e raiz**: mão de osso seria criatura.

## 5. Medir
### 5.4 O piloto
`medir_jornada.py --build <id>`: gasta pontos na ordem da lista `pilotos` (`livro/dados/necromante/builds.json`, campo `arvore`), escolhe peça pela linha principal da especialização e **joga** do jeito dela:
| Build | O piloto precisa saber |
|---|---|
| Todas | Estilhaço quando houver mana e nada melhor pronto; poção abaixo de 35%; esquiva em golpe avisado |
| Procissão | Ficar a até 8 m deles; Avançar sempre que pronto |
| Abade | Cerco quando 3 ou mais o cercam; recuar para trás dos três |
| Pira | Estalar quando um corpo pega 2 ou mais |
| Cova Rasa | Recuar até ter 2 corpos entre ele e o grupo; Vala em cima do corpo |
| Mão Fria | Manter 4 a 5,5 m; dar a volta na linha |
| Silêncio | Encher os nomes antes de entrar; Avançar no trecho apagado; sair do aviso |

**Primeiro a bancada** `medir_build`, para todas: nível 6, peças Raras de Poder 20 iguais, 40 pessoas em ondas de 8 com a mistura da F 4, 20 sementes. **Depois a jornada**, só para a linha de base e as builds que a fatia mexeu (3 ou 4).

| Medida | Como | Meta no vale |
|---|---|---|
| Dano por segundo | Dano feito ÷ segundos com inimigo acordado | 85 a 120% da referência |
| Vida perdida por luta | Já sai da jornada | Mediano 12 a 28% |
| Tempo de cada cidade | Entrar até dominar a praça | 85 a 115% da referência; nenhuma build primeira nas três |
| Mortes por vale, mediano | 24 jornadas por build, ordem CVP | 0,3 a 1,2 |
| Pior etapa, iniciante, CVP | Idem | 50% ou mais |
| Elemento | Mesma build com cada Essência, na bancada | Melhor ÷ pior: 1,15 ou menos |
| Uso | Parte do dano que vem do que a especialização muda | 30% ou mais |
| Espalhamento | Pior ÷ melhor build em tempo de vale | 1,25 ou menos |
| **Sem especialização, sem lendário, arma de osso** | Linha de base, antes e depois de cada fatia no mesmo dia | Vida perdida dentro de 3 pontos do que a B1a deixar escrito em `combate.md` |

**A linha de base mede-se duas vezes:** no fim da etapa 1 e no fim da B1a, que muda a luta toda. Builds com lendário acima de 120% na etapa 2: baixar as faixas em 20%, sem mexer nas cidades.
**Meta do Tormento** (etapa 3): mediano no nível esperado, 0,5 a 1,5 morte por vale; 15 a 25 min; nenhuma etapa abaixo de 50%. Fora disso, mexer só na linha daquele nível.
Com 24 jornadas uma morte muda uns 4 pontos: diferença menor que isso é sorte.

## 6. Construção
### 6.1 Etapas e levas
**A ordem é a de `revisao/plano.md`, seção 7.** Cada etapa se joga e se publica sozinha. A 0, a G1 e a E1 estão feitas. **Leva** = o pedaço do livro que entra; o campo `leva` de cada item diz a dele.
| # | Entra | Leva | Builds que se jogam | Pronto quando |
|---|---|---|---|---|
| **1** | Árvore em abas, variações, três especializações; Frio e Fogo; crítico; a Pá. **Em andamento, fecha como está** | **1** | Fogueira, Fila gelada, Coveiro, ainda com a barra única | Critérios 1 a 6 |
| **B1a** | **Vida, mana, poção, esquiva;** Estilhaço; o exército ergue-se sozinho; botões. Saem as curas de graça | **1** | As três, na barra `barra_da_etapa_1` | `revisao/plano.md`, critérios 1 a 6 |
| **B1b** | Tiro do Cajado, Guarda, ficha, linhas, raridades, um visual por peça, Poder | **1** | As três | Lá, 7 a 9; aqui, 9, 18 e 35 |
| **B2** | Fácil, Normal, Difícil; opções; música | – | | Lá, 10 |
| **B3** | Ouro; Aldara, a mercadora; Rui, o ferreiro; baú | – | | Lá, 11 |
| **2** | Lendários e Gravar; Tenebrário; Sopro, Vela posta, Apagar; Congelamento, Sangramento, Atordoamento; **a 1ª Ultimate: Ofício de trevas** | **2** | Ofício, Lâmina de gelo, Ossada, no núcleo; e as três da etapa 1 | [O capítulo dela](livro/lendarios-e-ultimate.md), 14 critérios; aqui, 7, 8, 10, 16, 33 e 34 |
| **2v** | **Varinha, a Varinha de Osso** | **5** | Atirador, no núcleo | Com ela e com o Cajado, 85 a 120% do meio, e jogam-se diferente |
| **B4** | Missões, com Telo; gente no mosteiro; minimapa | – | | Lá, 12 |
| **G2, R1** | A resistência aprende; acampamentos | – | | `resistencia.md` |
| **R3** | A Lapa, primeira masmorra; elites; pedra de melhoria | – | | `resistencia.md` |
| **3** | **Tormento 1 a 3,** nível 30; primários nas peças, anéis, amuleto; **Foice**; Silêncio, Mortalha, Pegada fria; Noite branca, a 2ª Ultimate; resistências | **4** | Ceifeiro | Critérios 11, 12, 18 a 20, 28, 29, 31, 32 |
| **E2, E3** | Mais eventos; Raio, Molhado e Paralisia; Corrente, Alcunha | **3** | Trovoada | `eventos.md`, 8; critério 27 |
| **4** | **Grimório, o Livro Proibido,** e o dos Gritos; Mandador, Ceifa, Cabido; Abade e Cova Rasa; Podridão, Vala, Bolor, Vala comum | **5** | Mestre dos mortos, Três trovões, Vigília, Vapor, Fogo-fátuo | Critérios 21 a 24 |
| **5** | **Masmorras de Pesadelo;** Rolo, Candeia, Relicário; Drenar, Costelas | **6** | Atirador inteiro | Critérios 13 e 14 |
| **6** | Tormento 4 a 6, Nível de mestre; **Foice de corrente**; Mó, Chão de vidro, Rasto; Cinza, De cova a cova, Calar; Dia de ira | **7, 8** | Vidro, Cego, Vala de peste | Critérios 15 e 17 |
| **C2** | O Cavaleiro da Morte, completo pelo molde | **C2** | As dele | `conferir.py capitao` diz que não falta nada |
| **C3** | Bruxa do Fogo, Clérigo Sombrio, Bruxa das Águas, Caçador Sombrio, uma por vez | **C3** | | Igual |

**Adiado:** E4, R2, R4 a R6, até a Lapa provar que é divertida; as levas 7 e 8 vêm depois delas ou caem. Gemas, juntar e filtro, até sobrar item. Temporadas e multiplayer, depois da segunda classe.
**A build joga-se na sua etapa com o núcleo dela** (campo `nucleo`: a especialização e duas ou três habilidades). O que ela traz no `builds.json` é a forma final, do nível 30. **Acertadas estão as três da etapa 1 e, na forma `na_etapa_2`, as seis da etapa 2;** as formas finais das outras trazem no campo `rever` a etapa em que se reveem, e o valor de hoje.
**Armas fechadas pelo usuário em 2026-12-25:** cada classe usa só as suas quatro. A lista está em [armas.md](livro/armas.md).
**Se apertar, corte:** a Guarda e metade das linhas passam da B1b para a B3; depois o Grau 4 e as levas 7 e 8. **Não corte:** poção, mana, Estilhaço, esquiva, especializações, o livro que guarda lendários, trocar de graça, a primeira Ultimate, o Tormento 1 a 3.

### 6.2 Animações e peso
Só ações que já existem, nos modelos que já existem. Mira, interrupção e recusa são as de hoje.
| O quê | Animação | Vale em | Desenhos a mais no pior quadro |
|---|---|---|---|
| Avançar, Estalar, Pira e Variações | `cast` ritmo 1,4 | 0,50 s | 0 (efeitos de hoje) |
| Sopro, Mortalha | `cast` ritmo 1,4 | 0,50 s | 1 cone; 1 anel |
| Cortejo, Vala | `summon` ritmo 1,6 | 0,79 s | Vala: 1 (disco e fendas numa malha, 600 triângulos) |
| Golpe do Cajado, Mão Fria, Terceira badalada | `staff_bolt`; até chegar, `attack` ritmo 1,25 | 0,27 s | 1: até 6 lâminas numa malha múltipla, 40 triângulos cada |
| Procissão, Osso que volta, Ossos teimosos | Lacaio: `spawn` | ao fim do `spawn` | 0: o corpo dá lugar ao lacaio |
| Crítico, Variações novas | As de hoje | igual | 0 a 1: número maior, brilho na mão |
| Arma de elemento | nenhuma | igual | 1, no cajado |
| Mangas de copista | Os gestos das habilidades, ritmo até 1,3 vez | mais cedo | 0 |
| Esquiva | `dash` | 0,35 s | 0 a 1: rasto |
| Poção | `drink`, só do tronco; até chegar, luz e som | 0,25 s | 1: clarão |
| Elementos | nenhuma | igual | Até 3: estados no corpo numa malha múltipla, ícones noutra, risco do raio |
| Abade | As do lacaio | 0,53 s | 8 a menos (4 figuras a menos) |
| Cova Rasa, Brasa funda | nenhuma | a cada 0,5 s | 1: todos os discos numa malha múltipla |
| Silêncio | Sair: `spawn` em ritmo 2. Voltar: o afundar de hoje | 1,5 s | Até 14 a menos em luta |

- O pior quadro medido tem 120 desenhos e 204 mil triângulos; tudo isto junto soma 9 desenhos e uns 3 mil triângulos, e um evento até 6 e 6 mil: 135 e 213 mil. Cabe no medido; na conta do `gdd.md` (144 e 247 mil), não: medir a cada fatia e, se passar, 7 inimigos.
- **Página:** efeito, ícone e tela são desenhados por código; som novo sai de `sons.py`. Até +0,3 MB na fatia 1 e +1 MB no total: de 45,6 para 46,6 de 50. Armaduras do fim só depois do Venâncio leve.
- Efeito novo entra em `Efeitos.ensaiar()` e tela nova em `Hud.telas()`, senão volta o engasgo.
- **Elementos:** forma e cor saem de `elementos.json`, sobre as nuvens e brilhos de `arte/efeitos.gd`. Um material só para todos os estados, com a forma num atlas desenhado por código. Até 8 pessoas com estado e 4 riscos de raio. Cinco sons curtos de `sons.py`, dentro dos +0,3 MB.
- Masmorra de Pesadelo: usa `pedreiro` e os blocos de hoje, até 45 desenhos e 45 mil triângulos. Uma região viva por vez.

### 6.3 Dados
Tudo em `livro/dados/`. O Programador copia para `projeto/dados/` só o que a etapa usa; `conta` nunca vai para o jogo.

### 6.4 Save
**Fatia 0:** versão 3, como em `expansao.md`, 4: herói de um lado, mundo do outro. Depois dela:
1. **3 para 4, na fatia 1:** `pontos += soma(graus − 1) + soma(treinos)`; `graus` e `treinos` saem; `nos = {}` e `espacos` = as três de hoje, e a 4ª no nível 5. A primeira abertura mostra "A página está em branco: N pontos" e leva à árvore. Quem fechar sem gastar joga normalmente.
2. **Daí em diante, só campos novos com valor padrão**, sem outra versão:

| Fica no herói | Fica no mundo |
|---|---|
| `nos`, `espacos`; `vida`, `mana`, `pocoes`; `livro`, `ouro`, `ferro`; `contas_ganhas`; `nomes_de` (cidades que já deram vida e ponto); `tormento_aberto`; `degrau`, `recordes`; `mestre`; `paginas_guardadas`; `escolhas_devidas`; `essencias` (habilidade de cada uma), `joias`, `ultimate` | `dificuldade` (Fácil a Tormento 6); `missoes`; guerra e eventos (`resistencia.md`, 10; `eventos.md`, 8) |

3. Peça antiga: `nivel` 1, 2 e 3 viram Poder 10, 20 e 30, com os mesmos números; o visual passa a ser o único da família; `melhorada` 0, sem lendário. Raridades: Simples, Marcado, Lavrado e Relíquia viram Comum, Mágico, Raro e Lendário. Os ids não mudam. Arma guarda `elemento`, `osso` se faltar.
   **O calor do save** vira vida, na mesma parte do máximo; a mana abre cheia, com 4 poções.
4. Vale já tomado: `tormento_aberto` 1, `contas_ganhas` = conquistas, e na etapa 2 uma escolha de poder por cidade.
5. Nó, poder ou família desconhecidos: o ponto volta, a peça fica sem poder ou vai para a lista guardada.

Teste: `salvo_v2_vale_zerado.json` (nível 7, 6 pontos, 3 peças, vale tomado) passa por 3 e 4 e abre com 6 pontos, as 3 peças e as 3 cidades.

### 6.5 No código
- Nó, lendário e Nível de mestre são **fontes** da conta única (passo 4). A conta tem as **quatro partes** do livro (`livro/combate.md`) desde a fatia 0: cada fonte diz em que parte soma, parte vazia vale 1. Na 0 só o primeiro tem número, com os treinos de hoje dentro, e o resultado sai igual ao de `Heroi` agora, inteiro a inteiro. Os tetos se conferem no fim de cada grupo.
- **Elemento** viaja com o golpe: `apanhar(dano, quem)` ganha um terceiro campo, `osso` se ninguém disser. A pessoa guarda até três estados, o tempo que falta e se está molhada; Lentidão usa o mesmo "lento" das Variações.
- Variação, nó de regra, especialização, lendário e regra de Masmorra passam pelo mesmo leitor de efeitos (seção 7.2). O jogo de hoje é o caso sem nenhum ligado.
- `Conquista` usa n (cidades já tomadas alguma vez **neste** nível do Tormento, mesmo que tenham caído); o herói usa `contas_ganhas`. Quem é dono da cidade agora é um terceiro campo. Hoje são um só: separar no primeiro passo da G1.
- Trocar especialização, apagar a página e mudar de dificuldade: recusado em luta, a dominar uma praça, em atividade ou com uma marcha a 45 m.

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
| Página | A tela, as regras de ponto, o botão da Ultimate, as passivas do Tronco; vida, mana, poção, esquiva, Guarda | As 6 escolas, 24 habilidades, 6 Ultimates, 6 especializações |
| Peças | Encaixes, raridade, Poder, ouro, Ferreiro; arma de elemento, resistências; as linhas | Armaduras e famílias; as linhas de lacaio |
| Poderes | 11, em `dados/comum/` | 49 |
| Elementos | Os seis, os dez estados, reações, Essências, quem é fraco a quê | Só qual especialização nasce com qual |
| Atributos e joias | Tudo. Cada classe só diz o principal | Nada |
| Mundo | Cidades, Tormento, Masmorras, missões, chefes; Nível de mestre: Capítulo e Enfermaria | Nível de mestre: Coro e Cinzas |

**Regra (Diretor): toda classe comanda os mortos, cada uma do seu jeito**, mas **nenhum lugar do vale exige ajudantes** (decisão 1 de `interface/identidade/direcao.md`, feita): lenha, praça, anta e moinho fazem-se com o herói sozinho, e quem tem ajudantes só vai mais depressa.
**Classe nova** = uma pasta em `livro/dados/`. Nada do que é das outras muda.
A peça só cai com linha que a classe usa.

As seis classes, com as armas de cada uma, o que falta em cada uma e o molde de classe nova, estão em `livro/classes.md`.

### 7.2 Efeito é feito de peças
Um poder é uma linha: `quando` (gatilho), `se` (condição), `faz` (efeitos), `limite`. São **nomes de uma lista fechada, com números**: sem conta, sem aninhar, sem linguagem dentro do JSON. Cada nome é uma função registrada.
**Poder novo só com peças que existem não pede código.** Peça nova é uma função, e passa a servir a tudo. Só se escreve a que a fatia usa.

A lista fechada, com a leva em que cada nome passa a ser preciso, é `livro/dados/comum/jogo/vocabulario.json`. Uma peça única pode pedir função própria: campo `funcao`.

- **Especializações** guardam os números na própria linha da árvore. Três pedem função própria: Pira (`gasta_corpo`), Mão Fria (`lamina`) e Silêncio (`guarda_no_livro`). Depois de feitas, valem para qualquer poder.
- **Contra laço sem fim:** efeito nascido de efeito não dispara outro, salvo o que `saltos` permite.
- **Texto da tela** sai de um molde por poder, com o número do sorteio no lugar. Ninguém escreve número à mão.
- Um teste lê todos os dados: nome desconhecido em `quando`, `se` ou `faz` é falha, com a linha.

### 7.3 Listas que crescem
| Lista | Onde | Para acrescentar |
|---|---|---|
| Regra de Masmorra | `pesadelo.json`, `regras` | Uma linha: `lado`, `desde_degrau`, `fere`, `nunca_com` e o efeito |
| Chefe | `pesadelo.json`, `chefes` | Uma linha: tipo que existe em `rpg.json`, `desde_degrau`, `truque`, `poderes` |
| Sala e tema | `pesadelo.json`, `moldes`, `temas` | Molde de sala e cor; o sorteio pega sozinho |
| Calabouço de outro tipo (mina, gruta, cripta) | `expansao.md`, 4 | Uma região pequena com `regras_extras` da mesma lista |
| Elemento, combinação | `elementos.json` | Uma linha; forma nova pede um desenho no atlas |
| Tormento | `tormento.json` | Um valor a mais em cada lista |
| Região, cidade, lugar, inimigo | Como em `expansao.md`, 1 e 4 | |

O sorteio guarda sempre o `id`, nunca a posição: acrescentar não muda save nem página já sorteada. Tirar da lista é `fora: true`, sem apagar.

### 7.4 O que mudaria com 2 a 4 jogadores (só marcado; nada se constrói agora)
`expansao.md` propõe 2 primeiro, e 3 ou 4 só depois de medir. Os números são ponto de partida.
| Regra | Sozinho | Em grupo |
|---|---|---|
| **Medida de cada um** | A vida é um número | A vida do inimigo é uma **barra só, de 0 a 100%**. O golpe de cada um tira a parte que tiraria no jogo **dele**, com a F e a dificuldade dele; o golpe que leva também vem na medida dele. Nível 5 e nível 30 jogam juntos, e ninguém carrega ninguém |
| **Tamanho do grupo** | × 1 | A barra vale × 1,7, 2,3 e 2,8 com 2, 3 e 4. Mesma quantidade de gente, por causa do teto de 8 |
| **Prêmio** | Cai no chão, dele | **Por pessoa**, no nível de cada um: cada um vê e pega só o seu; ouro e experiência inteiros para todos a até 30 m |
| **Bônus de grupo** | | +10% de experiência no grupo; a até 30 m de um companheiro, 15%. Só experiência: peça a mais obrigaria a jogar junto |
| **De quem é o mundo** | Dele | De **quem convidou**. O jogo propõe o de **quem está mais atrás na história**, e diz por quê |
| **Quem conquista a cidade** | Ele | O dono do mundo. Quem ajudou e ainda não a tem leva peça, experiência, missão e um **caminho aberto**: no mundo dele, essa cidade começa com metade dos quarteirões tomados. Conta, ponto e escolha, só na dele |
| **O que é do mundo** | | Cidades, preparo, chefes, ataques, vagas e eventos: os do dono. Só vida e dano são de cada um |
| **Exército** | Até 7 | O teto de figuras é do quadro e se reparte; lacaio acima do limite vira +8% por lacaio, como hoje. O Comando de cada um só vale para os seus |
| **Corpo** | Dele | De quem usar primeiro; o que alguém está usando fica reservado |
| **Vulnerável** | Aberto por ele | Aberto por um, serve a todos: é o que faz builds diferentes se ajudarem. O crítico é de cada um |
| **Dominar a praça** | Lacaios dele | Somam os de todos |
| **Quem eles atacam** | Até 3, ou 4 sem lacaio | O limite é por jogador, dentro dos 8 |
| **Morte** | Volta ao Santuário | Um companheiro levanta em 3 s; caem todos, voltam ao Santuário |
| **Mapa, bolsa, Página** | Param o jogo | Não param |
| **Masmorra** | 3 quedas; degrau dele | 3 do grupo; cada um no **seu** degrau, até o maior que tem aberto |

Para não doer depois, desde a fatia 0: conta, prêmio e efeito **têm dono**, e nenhum efeito pergunta "o jogador", pergunta "o dono". E o golpe chega ao inimigo como **parte da vida**, calculada na conta do dono: sozinho, dá o mesmo número de hoje.

## 8. Critérios (sim ou não)
1. Cada aba da árvore aparece deitada em 1280 × 720 sem rolar, e todo nó tem 84 de lado ou mais.
2. Tocar num nó não gasta ponto; só o botão Escrever gasta, e nó sem requisito diz o que falta.
3. Só uma especialização e só uma variação por habilidade ficam escritas ao mesmo tempo.
4. Apagar a página num Santuário devolve todos os pontos, sem custo, quantas vezes se queira.
5. No nível 5, com 4 pontos e nenhuma peça, as especializações Procissão, Pira e Mão Fria podem ser escritas, e cada uma muda o que um botão faz ou deixa de fazer.
6. O save de versão 2 do teste abre com nível, peças, cidades e pontos certos, e a cópia dele existe.
7. Duas peças de mesmo Poder, encaixe e raridade podem ter números diferentes, e a tela mostra a faixa de cada linha e a do poder lendário.
8. Desmanchar uma peça Lendária guarda o poder no Livro, com a melhor sorte já vista, e ele grava-se numa Rara ou Lendária do tipo certo, por 250 de ouro e 2 de Ferro a cada 10 de Poder, sem sumir do Livro.
9. A comparação mostra Dano, Vida, Resistir, Exército e cada linha que muda, e vestir a peça muda a ficha exatamente nesses valores.
10. O piloto fecha o vale com cada build disponível (na etapa 2, as seis do campo `na_etapa_2`), dentro das metas da seção 5.4, e a linha de base não sai dos 3 pontos.
11. Tomadas as três cidades do vale ao mesmo tempo, uma vez, abre-se o Tormento 1; as cidades voltam a ser livres e nível, peças, livro, ouro e limite de lacaios ficam.
12. Repetir a conquista noutro Tormento, ou reconquistar uma cidade que caiu, não dá de novo ponto, vida permanente nem lacaio.
13. Uma Masmorra de Pesadelo vai da porta ao prêmio em 3 a 5 min com o piloto mediano, e valem as regras mostradas na escolha.
14. Das três páginas oferecidas, pelo menos uma não tem regra que fere a especialização atual.
15. Com qualquer build, nunca há mais de 8 inimigos, 7 lacaios e 3 corpos, 150 desenhos e 250 mil triângulos; nenhum sombreador é montado durante a luta; a página fica em até 50 MB.
16. Um poder de teste, escrito só em dados com peças existentes, funciona e aparece na tela sem mudar código.
17. Uma classe de teste, só em dados, com o corpo do Venâncio, 1 escola e 1 especialização, abre a Página dela e não recebe peça de outra classe.
18. As peças guardadas antes da B1b dão os mesmos números; do nível 1 ao 9, com elas, só muda o dano do golpe do Cajado e da Pá.
19. Do nível 1 ao 30, todo ponto escreve regra, Variação, habilidade ou um passo que muda um dos quatro números.
20. A ficha mostra as quatro partes, e multiplicá-las à mão dá o dano que aparece. Em 200 golpes, o crítico sai entre metade e uma vez e meia do esperado.
21. Três peças da mesma armadura dão o efeito escrito, e tirar uma apaga-o na hora.
22. Desmanchar nunca aceita peça vestida ou travada.
23. Sem especialização, Essência nem arma de elemento, todo dano é osso.
24. Trocar a Essência do Estalar muda o que se vê acontecer aos inimigos, sem trocar especialização nem nó.
25. Numa foto em cinza, sem cor, distinguem-se os elementos pela forma, e nenhum se confunde com aviso inimigo.
26. Ninguém é imune: qualquer inimigo leva pelo menos 80% do dano comum e recebe o estado; no chefe, o que trava enche a barra.
27. Gelar e depois Estalar quebra o gelo; molhado leva dois saltos de raio; nenhuma combinação acende outra.
28. Toda peça de Poder 40 a 60 mostra, logo abaixo da linha fixa, um dos dois primários do seu encaixe com a faixa; nenhuma de Poder 10 a 30 mostra.
29. Vestir uma peça com atributo muda os quatro números exatamente no que a comparação mostrou, e a tela avisa quando se ganha ou se perde um limiar.
30. Com a Essência de fogo na arma, a cabeça do cajado tem chama, o golpe comum acende gente, e o Estalar continua de osso; tomada a 1ª cidade, o jogador escolhe entre fogo e frio.
31. A ficha mostra as resistências numa linha só, com fogo, luz e raio no máximo; cada uma reduz algo que existe no jogo, e nenhuma, no teto, zera um golpe.
32. Nenhuma peça mostra mais de 6 linhas, e só sai nela o que `pecas.json` permite.
33. Aproveitar um estado dá crítico certo, uma vez a cada 4 s por pessoa, e a tela mostra quem produziu e quem aproveitou.
34. A Ultimate volta 60 s depois de acabar, seja o que for que se vista, tem botão próprio, e nenhum uso tira mais de 20% da vida de um chefe.
35. Trocar o Cajado pela Pá muda ritmo, alcance e número de pessoas atingidas, e o piloto percebe as três.
36. `python3 livro/conferir.py` termina sem erro, e nenhum número de regra está no código.

## 9. Riscos
- **Coisa demais na ficha.** A ficha chega na B1b e as joias na etapa 3, nunca juntas. Se o usuário não souber dizer para que serve um atributo, ele sai da tela e fica só o limiar.
- **Duas curvas ao mesmo tempo:** os primários e o Tormento nascem na mesma etapa. Medir primeiro sem primários, depois com, e só então fixar a tabela do Tormento.
- **Linha de peça que ninguém lê.** Seis linhas é o teto. Se o jogador só olhar a seta, as resistências saem das pernas e ficam em peito, pés e anéis.
- **Elemento que só muda a cor.** Se numa partida o usuário não notar diferença entre dois, um deles sai. Podridão é o mais fácil de cortar.
- **Tela cheia.** Um estado por pessoa é o que segura; se ainda pesar no celular, some o efeito no corpo e fica o ícone.
- **As contas da seção 5 são modelo.** Silêncio e Cova Rasa são as menos certas; por isso ficam nas etapas 3 e 5, depois de o piloto saber medir builds.
- **O mediano já cai menos do que a meta** (0,3 a 0,4 por vale), e a B1a alivia mais. Se o vale virar passeio, baixa-se a poção, depois a mana; o resto do aperto vai para o Tormento, não para as cidades de hoje, por causa do iniciante.
- **Mão Fria contra a linha:** se o piloto a vencer de longe sem risco, a linha avança 2 m contra quem a acerta três vezes de fora.
- **Conteúdo repetido:** com três corpos na vila, o Tormento vive das regras e das builds. A primeira leva do Estúdio de Personagens rende mais aqui do que em qualquer outro lugar.
- **Leitor de efeitos grande cedo demais:** na etapa 1 ele faz só o que as três builds pedem.
- **Muita coisa para escolher.** 24 habilidades assustam. O filtro, as builds prontas e o Provar são parte da etapa, não enfeite.
- **As levas são do papel.** Se uma habilidade não se sente diferente quando jogada, sai do livro, e não vira a próxima.
- **A pior combinação** está em `livro/combate.md`. O piloto joga-a na etapa 3.
