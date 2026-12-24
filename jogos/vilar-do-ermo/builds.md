# Vilar do Ermo: árvore, peças, builds e o jogo depois de zerar

Desenho de 2026-12-24, ainda não construído. Vale sobre "Níveis", "Habilidades" e "Itens" do `gdd.md` (seção 9) conforme cada fatia da seção 6 entrar.
O que não está aqui não muda. Os números do vale em `defesas.json` e `mundo.json` ficam como estão. A base técnica é a de `expansao.md`.

**Em uma frase:** a cada nível ele escreve uma linha no livro, a cada peça escolhe uma margem, e as duas juntas mudam **como** se luta, não só quanto se bate.

**Decisões tomadas** (o usuário pediu para não ser consultado)
1. A árvore é uma tela só, com 3 ramos e 48 nós, 36 casas na tela. O coração dela é o **Voto**: uma regra que muda o jogo, uma por vez, ao alcance no **nível 5**.
2. Poder que muda habilidade se chama **Glosa** (nota de margem). Achou uma vez, fica no livro e pode ser copiada para outra peça. Sorte acelera, não tranca.
3. Seis builds. A referência é o jogo de hoje sem Voto; todas ficam entre 85 e 120% dela.
4. Depois de zerar: **o Inverno** (dificuldade do mundo, em 6 níveis) e **Vigílias** (calabouço de 4 min com regras sorteadas, sem fundo).
5. Trocar a árvore é de graça. Morrer nunca tira nó, peça nem glosa.
6. Tudo cresce por lista: classe, nó, glosa, regra, chefe e sala entram com dados, montados de **gatilho, condição e efeito** (seção 7).
7. **Nenhum modelo novo** em nenhuma fatia: a página tem 45,6 MB de 50.
8. **Quatro atributos, quatro números:** cada atributo sobe um dos quatro números que a tela já mostra. Vêm das **6 peças** (nível 4 a 6), das joias, dos cartões e do Voto. Tudo isso começa no **nível 10**: o vale de hoje não muda.
9. **Do nível 1 ao 30, nenhum ponto é só enchimento:** os nós que só somam número têm 2 graus, quase todos de 8% ou mais, e a cada 5 níveis há uma escolha grande (1.6).
10. **Sem sorteio de crítico:** o golpe forte se conta e se vê chegar (5.2).
11. **Cinco elementos dele e um deles:** osso, frio, fogo, raio e podridão; a luz é da gente. Cada um tem um estado que muda a luta. Troca-se com a **arma** ou com uma glosa, a **Rubrica**, sem segunda árvore (2.8). Peças de defesa resistem a fogo, luz ou raio: o que de fato o fere (2.9).

## 0. O que vem do gênero
**Aviso:** a rede daqui bloqueia os sites. Os fatos vêm de **resumos de busca**; nenhuma página foi aberta inteira. Onde as fontes discordam, está dito.

| Diablo IV hoje | Fonte | O que virou aqui (escolha nossa) |
|---|---|---|
| Árvore refeita em abril de 2026: passivos saíram dela, e cada habilidade tem ramos próprios | [Xbox](https://news.xbox.com/en-us/2026/04/22/diablo-4-skill-tree-overhaul/), [Icy Veins](https://www.icy-veins.com/d4/news/diablo-4-skill-tree-rework-deepens-buildcraft-like-never-before/) | Cada habilidade tem 3 **Letras** que se excluem. Mantivemos passivos, porque aqui são só 6 habilidades |
| Passiva-chave no fim da árvore, só uma (modelo anterior; [uma fonte](https://www.diablobytes.com/diablo-iv/guides/skill-tree-rework/) diz que saíram) | [Sportskeeda](https://www.sportskeeda.com/mmo/all-diablo-4-necromancer-key-passives-explained) | **Voto**, no meio da árvore e não no fim, para a build nascer cedo |
| Livro dos Mortos: escolher o tipo de lacaio ou **sacrificá-lo** por um bônus permanente | [Maxroll](https://maxroll.gg/d4/resources/necromancer-book-of-the-dead), [Ginx](https://www.ginx.tv/en/necromancer-book-of-the-dead) | Votos do Abade (poucos e grandes) e do Silêncio (nenhum em campo) |
| Lacaios passam para dentro da árvore em 2026 | [PC Gamer](https://www.pcgamer.com/games/rpg/diablo-4-lord-of-hatred-has-a-special-gift-for-necromancers-who-want-to-be-surrounded-by-28-skeletons-and-druids-who-hate-being-bears/) | Um livro só, sem segunda tela |
| Desfazer peça lendária guarda o poder no Códice, reutilizável | [Icy Veins](https://www.icy-veins.com/d4/guides/legendary-aspects-codex-of-power-guide/), [PC Gamer](https://www.pcgamer.com/diablo-4-legendary-crafting) | Raspar uma peça passa a glosa para o **Livro das Margens** |
| Têmpera deixou de ser sorteio; aprimorar melhora a qualidade (2.5). Outra fonte descreve de outro jeito | [Blizzard](https://news.blizzard.com/en-us/article/24242857), [Icy Veins](https://icy-veins.com/d4/news/diablo-4-devs-explain-why-tempering-and-masterworking-changed/) | **Emendar** escolhe a linha; **Iluminar** nunca falha |
| Tormento vai a 12 níveis e abre pelo Fosso (o degrau exigido varia por fonte) | [GamesRadar](https://www.gamesradar.com/games/diablo/its-going-to-be-really-f-ing-hard-diablo-4-is-getting-8-new-difficulty-tiers-in-lord-of-hatred-because-blizzard-wants-op-builds-to-actually-have-to-try/), [Mobalytics](https://mobalytics.gg/diablo-4/guides/endgame-torment-progression-guide) | 6 Invernos, abertos por Vigília ou pelo vale |
| Masmorra do Pesadelo: regras boas e ruins num sigilo | [Mobalytics](https://mobalytics.gg/diablo-4/guides/nightmare-dungeons) | Vigília: 1 regra boa e 1 a 3 ruins, escolhida entre 3 páginas |
| Planos de Guerra: o jogador monta a própria lista de atividades | [Icy Veins](https://www.icy-veins.com/d4/guides/war-plans-overview/) | O **Rol** do Inverno, 5 tarefas em qualquer ordem |
| Tabuleiro de paragon: nós comuns, raros e um lendário por tabuleiro | [Maxroll](https://maxroll.gg/d4/resources/paragon-boards) | **Necrológio:** 2 páginas de 5 × 5 |

| Quatro atributos comuns, um principal por classe; as fontes discordam do que cada um dá em cada classe | [Sportskeeda](https://www.sportskeeda.com/esports/diablo-4-primary-stats-effects-every-class-explained), [Blizzard Watch](https://blizzardwatch.com/2023/06/06/core-stats-diablo-4/) | **Punho, Saber, Voz e Fôlego**, com o mesmo efeito em toda classe (2.5) |
| Dano soma dentro de um grupo e multiplica entre grupos | Resumo do Diretor, sem página para citar | Sete grupos à vista, com teto (5.2) |
| Talismã: um selo abre espaços de amuleto, com bônus de conjunto | [Icy Veins](https://www.icy-veins.com/d4/guides/talisman-system-overview/), [Blizzard Watch](https://blizzardwatch.com/2026/04/29/use-seals-charms-diablo-4s-new-talisman-system/) | **2 anéis, 1 amuleto e 1 selo** (2.6), conjuntos de 2 e de 4 (2.7) |
| Cubo: três peças viram uma | [Grindout](https://grindout.com/diablo-4/guides/talismans), só para selos | **Juntar**, no Scriptorium, sem sorte ruim (2.3) |
| Crítica: depois do nível 30 a 40 sobram pontos sem escolha interessante | Forbes, lida pelo Diretor; não a achei na minha busca. Queixa parecida: [Den of Geek](https://www.denofgeek.com/games/diablo-4-skil-tree-update-patch-notes/) | Tabela do nível 1 ao 30 (1.6) |
| Dano físico de um lado; fogo, raio, frio, veneno do outro, com uma resistência para cada um | [Sportskeeda](https://www.sportskeeda.com/mmo/what-physical-non-physical-damage-diablo-4), [resistências](https://sportskeeda.com/mmo/how-elemental-resistance-work-diablo-4) | **Elementos** com estado próprio (2.8). Resistência só ao que alguém usa contra ele (2.9) |
| Cada encaixe tem um bônus de nascença e a sua lista de sorteio: bota mexe em movimento, arma em dano, joia em resistência. Raro com 1 de nascença e 2 a 4 sorteados, conforme a fonte | [Game8](https://game8.co/games/Diablo-4/archives/415776), [Maxroll](https://maxroll.gg/d4/resources/equipment), [Segmentnext](https://segmentnext.com/diablo-4/mechanics/item-affixes); a esquiva da bota e a resistência a um elemento, do Diretor | Cada encaixe tem uma família **de número** e uma **de jeito** (2.1); arma de elemento e resistências (2.9) |
| Grupo: cada um vê vida e dano na própria medida; saque individual; quem está mais atrás na história deve convidar | [Windows Central](https://www.windowscentral.com/gaming/diablo-4-dev-sheds-light-on-campaign-co-op-progression-party-scaling), [GamesRadar](https://www.gamesradar.com/diablo-4-lead-clarifies-how-campaign-co-op-progress-will-work), [Maxroll](https://maxroll.gg/d4/resources/multiplayer) | Seção 7.4 |

## 1. Árvore: "a Página"
### 1.1 Tela (celular deitado, base 1280 × 720)
- **Árvore à esquerda, 900 × 600.** Três faixas deitadas, uma por ramo: **Ossos** (exército), **Cinza** (corpo e estouro), **Frio** (ele mesmo).
- 7 colunas a cada 126, 2 linhas por ramo a cada 96. Nó de 84 × 84. Tudo cabe sem rolar nem aproximar.
- **Painel à direita, 340:** nome, efeito agora e no próximo grau, o que falta, botão **Escrever** (300 × 80). Tocar num nó só mostra; quem gasta é o botão.
- Quadrado = passivo, redondo = habilidade, selo grande = Voto. **As três Letras de uma habilidade são uma casa só**, um losango alto (84 × 180) que ocupa as duas linhas; tocar nele mostra as três no painel, em botões de 300 × 80. Escrito: verde-água. Possível: âmbar. Fechado: cinza, com o que falta no painel.
- Um `_draw` único desenha os nós e as ligações. Em pé: um ramo por vez, com abas, e o painel embaixo. Nó de fatia não construída não aparece.

### 1.2 Pontos
- 1 por nível, mais 1 por cidade com os nomes arrancados (só na primeira vez de cada). Vale: 8 pontos, até 11. Nível 30: **29, até 32**. Os nós que podem estar escritos juntos pedem 66: dá para menos da metade.
- **Requisito:** o nó indicado em "Pede" e um total de pontos já gastos em qualquer ramo: 2 na coluna 3, 3 nos Votos, 4 na 5b, 6 na 6, 9 na 7.
- Habilidade aberta de graça no nível conta como grau 1 para o requisito, mas não como ponto gasto.
- **Excluem-se:** as três Letras da mesma habilidade (salvo a Letra dobrada, 1.6); os seis Votos entre si. No lugar de "Escrever" aparece "Trocar", que devolve 1 e gasta 1.
- **Redistribuir:** "Raspar a página", em qualquer marco, fora de luta, **sem custo e sem limite**. Dentro da tela, "Voltar" desfaz o que se pôs desde que ela abriu, em qualquer lugar.
- **Conta:** `(1 + nível e peças) × (1 + árvore)`. Os treinos passam de 5 graus de 8% somados para 2 de 9% que multiplicam. Previsto no vale: dano perto do de hoje, com um pouco mais de vida. Quem confere é a linha de base (5.4).

### 1.3 Nós
Preço: 1 ponto por grau. *grátis* = o grau 1 vem com o nível. F = fatia em que entra. **•** = nó comum a qualquer classe (seção 7).

**Ossos (exército)**

| Col. | Nó | Graus | Pede | Efeito por grau | F |
|---|---|---|---|---|---|
| 1a | **Ossos fortes** | 2 | – | +9% de vida dos lacaios. **2º:** recém-erguido leva metade do dano por 3 s | 1 |
| 1b | **Fio novo** | 2 | – | +9% de dano dos lacaios. **2º:** lacaio que derruba alguém bate outra vez, sem pausa | 1 |
| 2a | **Toque de avançar** | 3, o 1º *grátis* | – | Habilidade; grau 1 de graça no nível 2 | 1 |
| 2b | **Passo junto** | 3 | Ossos fortes | Lacaio a até 4 m dele leva 8% menos dano | 1 |
| 3a | **Letra: Cerco** | 1 | Toque de avançar; 2 gastos | Quem está a 4 m do ponto só ataca lacaio por 3 s; o bônus de dano da ordem cai à metade | 1 |
| 3b | **Letra: Carga** | 1 | Toque de avançar; 2 gastos | O 1º golpe de cada lacaio vale 2 vezes e faz tropeçar; a ordem dura 40% menos | 1 |
| 3c | **Letra: Roda** | 1 | Toque de avançar; 2 gastos | Em vez de ir, os lacaios **voltam** e o cercam por 3 s, com metade do dano recebido; quem entra na roda fica lento | 2 |
| 4a | **Voto da Procissão** | 1 | Fio novo; 3 gastos | Regra própria, seção 1.4 | 1 |
| 4b | **Voto do Abade** | 1 | Ossos fortes; 3 gastos | Regra própria, seção 1.4 | 4 |
| 5a | **Cortejo** | 3, o 1º *grátis* | – | Habilidade; grau 1 de graça no nível 5 | 1 |
| 5b | **Dízimo maior** | 3 | Fio novo; 4 gastos | +1 de calor por queda feita por lacaio | 1 |
| 6a | **Letra: Cortejo curto** | 1 | Cortejo; 6 gastos | Recarga 30 vira 16,5 s, mas ergue no máximo 2 | 1 |
| 6b | **Letra: Cortejo de guerra** | 1 | Cortejo; 6 gastos | Todo o exército bate 40% mais por 8 s; custa mais 10 de calor | 1 |
| 6c | **Letra: Despedida** | 1 | Cortejo; 6 gastos | Os que passam do teto não somem: no fim do tempo correm e estouram, com 60% do dano do Estalar | 2 |
| 7a | **Livro cheio** | 3 | Cortejo; 9 gastos | Cada lacaio de pé dá a ele +1,5% de dano | 1 |
| 7b | **Ossos teimosos** | 3 | Dízimo maior; 9 gastos | A cada 14, 11 ou 8 s, o lacaio que cai volta em 2 s com 40% da vida | 1 |

**Cinza (corpo e estouro)**

| Col. | Nó | Graus | Pede | Efeito por grau | F |
|---|---|---|---|---|---|
| 1a | **Cinza fina** • | 2 | – | +9% de dano das habilidades e queimas. **2º:** habilidade que pega 3 ou mais devolve 10% da recarga | 1 |
| 1b | **Brasa guardada** • | 2 | – | +9 de calor máximo. **2º:** o que ele ganha passa do máximo em até 20, como na Carvoaria | 1 |
| 2a | **Estalar ossos** | 3, o 1º *grátis* | – | Habilidade; grau 1 de graça no nível 3 | 1 |
| 2b | **Osso limpo** | 3 | Brasa guardada | Colher rende 10% mais; o corpo dura 2 s a mais | 1 |
| 3a | **Letra: Estouro largo** | 1 | Estalar ossos; 2 gastos | Raio 40% maior, dano 25% menor | 1 |
| 3b | **Letra: Estouro seco** | 1 | Estalar ossos; 2 gastos | Raio 30% menor, dano 60% maior | 1 |
| 3c | **Letra: Estouro que prende** | 1 | Estalar ossos; 2 gastos | Metade do dano, e prende por 1,5 s | 2 |
| 4a | **Voto da Pira** | 1 | Cinza fina; 3 gastos | Regra própria, seção 1.4 | 1 |
| 4b | **Voto da Cova Rasa** | 1 | Cinza fina; 3 gastos | Regra própria, seção 1.4 | 4 |
| 5a | **Vala aberta** | 3 | – | Habilidade; aprende-se com 1 ponto a partir do nível 4 | 4 |
| 5b | **Terra pesada** | 3 | Cinza fina; 4 gastos | Quem queima, está preso ou lento bate 5% mais fraco | 4 |
| 6a | **Letra: Vala larga** | 1 | Vala aberta; 6 gastos | Raio 40% maior, prende 30% menos tempo | 4 |
| 6b | **Letra: Vala funda** | 1 | Vala aberta; 6 gastos | Quem está preso leva 50% mais dano (não soma com lâmina presa: vale o maior) | 4 |
| 6c | **Letra: Vala que segue** | 1 | Vala aberta; 6 gastos | Abre-se debaixo dele e anda com ele; deixa lento em vez de prender | 4 |
| 7a | **Cova que paga** | 3 | Osso limpo; 9 gastos | Todo corpo gasto, de qualquer jeito, devolve 1 de calor | 1 |
| 7b | **Mão aberta** • | 2 | Cinza fina; 9 gastos | +8% de alcance em estouro, vala, queima e sopro | 1 |

**Frio (ele mesmo)**

| Col. | Nó | Graus | Pede | Efeito por grau | F |
|---|---|---|---|---|---|
| 1a | **Mão pesada** • | 2 | – | +9% de dano dele. **2º:** depois de derrubar alguém, o golpe seguinte sai 30% mais cedo | 1 |
| 1b | **Pano grosso** • | 2 | – | 3% menos dano recebido. **2º:** o primeiro golpe de cada luta não o faz tropeçar | 1 |
| 2a | **Sopro frio** | 3 | – | Habilidade; aprende-se com 1 ponto a partir do nível 3 | 4 |
| 2b | **Mão certa** • | 2 | Mão pesada | +12% de dano em quem está preso, lento ou de lâmina presa | 1 |
| 3a | **Letra: Geada** | 1 | Sopro frio; 2 gastos | Prende por 1,2 s em vez de deixar lento | 4 |
| 3b | **Letra: Sopro longo** | 1 | Sopro frio; 2 gastos | Vira faixa de 8 m, com 30% mais dano | 4 |
| 3c | **Letra: Sopro que colhe** | 1 | Sopro frio; 2 gastos | Colhe os corpos do cone, cada um por 60% do calor. Com a Procissão, que não colhe, fica fechada | 4 |
| 4a | **Voto da Mão Fria** | 1 | Mão pesada; 3 gastos | Regra própria, seção 1.4 | 1 |
| 4b | **Voto do Silêncio** | 1 | Pano grosso; 3 gastos | Regra própria, seção 1.4 | 4 |
| 5a | **Mortalha** | 3 | – | Habilidade; aprende-se com 1 ponto a partir do nível 6 | 4 |
| 5b | **Passo leve** • | 2 | Mão pesada; 4 gastos | 5% menos recarga | 1 |
| 6a | **Letra: Linho repartido** | 1 | Mortalha; 6 gastos | Ele e os lacaios levam 40% menos; nada passa para o lacaio | 4 |
| 6b | **Letra: Linho curto** | 1 | Mortalha; 6 gastos | Recarga 40% menor, dura metade | 4 |
| 6c | **Letra: Linho que gela** | 1 | Mortalha; 6 gastos | Quem bate nele fica lento por 2 s | 4 |
| 7a | **Vigília longa** • | 3 | Mão certa; 9 gastos | Cada queda feita por ele: +2% de dano por 6 s, até 5 vezes | 1 |
| 7b | **Último calor** • | 2 | Pano grosso; 9 gastos | Com menos de 35% do calor, 9% menos dano recebido | 1 |

### 1.4 Os seis Votos
| Voto | O que muda | O que custa | Bordas |
|---|---|---|---|
| **Procissão** | A cada 4 s, um corpo a até 8 m dele se ergue **sozinho**, sem gesto, por metade do calor. Lacaios batem 15% mais; dízimo +1 | Golpe dele −35%. **Não pode colher** | Conta cheia: espera. O erguido conta no dobre. Segurar o botão: recusa, som seco |
| **Abade** | Só **3** lacaios, enormes: 1,5 vez vida e dano, +0,2 por conta além de 3 (2,3 com 7). O golpe pega 3. Cada um vale 2 no dobre | Perder um é perder um terço | Limite de 2 elites não vale. Fazer o voto com mais de 3: os de menos vida afundam. Escala 1,12 |
| **Pira** | Estalar gasta **um corpo** a até 8 m, e não um lacaio. Recarga 3 s, 6 de calor. O estouro é de **Fogo** (2.8) | Lacaios batem 30% menos | Sem corpo: gasta lacaio, com a recarga de 10 s. Escolhe o corpo que pega mais gente. Linha da ponte: aberta pelo estouro, não abre por estouro de novo por 8 s |
| **Cova Rasa** | Corpo no chão **queima** quem está a 2,5 m: 2,5 por segundo, crescendo com o dano dele e das habilidades; é **Podridão** (2.8). O corpo dura 6 s a mais | Erguer custa o dobro | Conta a cada 0,5 s, não faz tropeçar. No máximo 2 queimas na mesma pessoa. Até 3 corpos, como hoje |
| **Mão Fria** | O golpe vira **lâmina que anda 6 m** a 14 m/s e atravessa 3. É de **Frio** (2.8) | Dano 75%; 2 de calor por golpe que acerta; lacaios −10% | Com 10 de calor ou menos, volta ao golpe comum. Na linha fechada, para no primeiro e vale 25%. Casa e muro param a lâmina. Não fere tranqueira |
| **Silêncio** | Os lacaios ficam **no livro**. Cada nome guardado: +4% de dano e 4% menos dano recebido. Quem ele derruba devolve 2 de calor | Ninguém o protege: 4 atacam por vez. Cada tropeço dele apaga 1 nome | Ver abaixo |

**Silêncio, regras:** erguer um corpo guarda um nome; os emprestados do ossário também entram, mas não contam no dobre. Os nomes **saem do chão para trabalhar** e voltam depois:
a até 8 m de tranqueira ou carro, no dobre (do começo ao fim) e em lugar que pede lacaio. **Avançar** os solta para lutar pelo tempo da ordem: é a isca de Pedralva.
Estalar gasta um nome, em volta dele. A Rezadeira apaga um nome a até 7 m. Sem espaço para sair, espera 1 s e tenta de novo. A vida de cada um não muda no livro.

### 1.5 Habilidades: leva 3 de 6
As três novas já têm números em `rpg.json`. Muda só: **Vala** com ritmo 1,6 (efeito em 0,79 s, não 1,01), livre aos 1,5 da animação, e nível 4; **Sopro** nível 3 e **Mortalha** nível 6, as duas com ritmo 1,4.
Cada uma se aprende com 1 ponto. Os 3 espaços se trocam na Página, fora de luta. Com Silêncio, a Mortalha gasta 1 nome por golpe desviado.

### 1.6 Do nível 1 ao 30: o que se sente em cada um
Todo nível dá 1 ponto, que escreve regra, Letra, habilidade ou um passo visível num dos quatro números (9% nos nós de base). E mais:
| Nível | Vem | Nível | Vem |
|---|---|---|---|
| 2, 3 e 5 | Avançar, Estalar, Cortejo, de graça | 12 | **2º anel**, e uma conta do exército |
| 3, 4 e 6 | Sopro, Vala e Mortalha podem ser aprendidos | **15** | Atributo, **amuleto** e **Emenda do Voto** |
| 4 | Conta, e a primeira Letra | 18 | Conta |
| 5 | O Voto | **20** | Atributo, **selo** e **Letra dobrada** |
| 8 | Letras do Cortejo, da Vala e da Mortalha | 24 | Conta |
| **10** | Atributo e **1º anel** | **25** | Atributo e **Grau 4** |
| 11 | A última coluna da Página | **30** | Atributo, **2ª Letra dobrada**, Necrológio |

Ponto de nome arrancado adianta a Letra, o Voto e as colunas em um nível cada.

| Escolha grande | O que é |
|---|---|
| **Atributo** (10, 15, 20, 25, 30) | Um cartão: **+3 num dos quatro** (2.5), tanto quanto uma peça boa, mas à escolha. São cinco ao todo |
| **Emenda do Voto** (15) | Ou o que ele **dá** sobe um quarto, ou o que ele **custa** cai à metade. Custo de regra (não colher, ninguém o protege) não cai |
| **Letra dobrada** (20 e 30) | Numa habilidade à escolha, valem duas das três Letras |
| **Grau 4** (25) | Uma habilidade à escolha dá mais um passo, igual ao último |

Tudo se troca de graça ao raspar a página. Adiar a escolha não perde nada: ela espera no marco.

## 2. Peças
### 2.1 O que uma peça tem
| Parte | Regra |
|---|---|
| **Família** (2 por encaixe) | Decide a linha fixa. Sorteio meio a meio |
| **Linha fixa** | Valor da tabela × nível × sorte de **0,90 a 1,10**. Peça antiga = 1,0 |
| **Linha de atributo** | Só do nível 4 em diante, em toda raridade: um de dois atributos do encaixe (2.5), com a faixa à vista. Vem logo abaixo da fixa |
| **Linhas extras** | 0 a 3, entre as que aquele encaixe aceita, sem repetir. A tela mostra a faixa: "+9% (6 a 11)" |
| **Glosa** | 0 ou 1. Só Lavrado e Relíquia nascem com ela |
| **Nível 1 a 6** | No vale até 3. Do 4 ao 6 vem do Inverno, com o visual do kit 3 em outro tom de metal, até chegar o Venâncio leve |

| Encaixe | Família de número, a de hoje (por nível) | Família de jeito, a nova (por nível) |
|---|---|---|
| Arma | **Báculo:** +12% de dano | **Vara de cinza:** +12% de habilidades e queimas. Aqui o jeito é o **elemento** (2.9): as duas podem ter |
| Cabeça | **Capuz:** +6% de dano dos lacaios | **Coifa:** o 1º golpe depois de uma habilidade bate +10% |
| Peito | **Hábito:** +10 de calor | **Cilício:** quando ele apanha, os lacaios a até 5 m batem +5% por 3 s |
| Braços | **Braçais:** +6% de vida dos lacaios | **Mangas de copista:** ergue e colhe 5% mais depressa |
| Pernas | **Grevas:** 2% menos dano recebido | **Barra pesada:** só tropeça com golpe 8% maior |
| Pés | **Botas:** 3% menos recarga | **Sandálias:** depois de uma habilidade, anda 4% mais depressa por 2 s |

Antes, quatro das novas eram só outro número. O jeito não cabe nos quatro números da comparação: a tela escreve a frase ao lado deles. A animação acompanha as Mangas (ritmo até 1,3 vez o de hoje).

A família nova terá modelo próprio no nível 1 (`<encaixe>_t1b.glb`, a caminho do Estúdio de Personagens). Até chegar, usa o modelo da antiga, com outro nome.

| Raridade | Extras | Glosa | Chance no vale | Tinta ao raspar (× nível) |
|---|---|---|---|---|
| Simples | 0 | não | 60% | 1 |
| Marcado | 1 | não | 28% | 2 |
| Lavrado | 2 | sim | 10% | 5 |
| Relíquia | 3 | sim, na metade de cima da faixa | 2% | 12 |

**Extras:** os 8 de hoje, mais 9. Conta igual: `faixa × (0,6 + 0,2 × nível)`.
| Extra novo | Faixa | Sai em |
|---|---|---|
| Habilidades e queimas (%) | 4 a 8 | arma, cabeça, braços |
| Alcance (%) de estouro, vala, queima e sopro | 3 a 5 | arma, braços |
| Dano em preso, lento ou lâmina presa (%) | 5 a 9 | arma, braços, pés |
| Calor por queda feita por ele | 1; do nível 4 em diante, 1 a 2 (sem a conta) | cabeça, peito |
| Duração (%) | 4 a 7 | cabeça, pés |
| Menos dano recebido (%) | 1 a 2 | peito, pernas |
| **Dano de um elemento** (%) | 6 a 11 | arma, cabeça, braços, anéis (2.9) |
| **Resistência a um elemento** (%) | 6 a 10 | peito, pernas, pés, anéis (2.9) |
| Resistência a todos (%) | 2 a 4 | anéis, amuleto |

Onde sai cada um dos 17: tabela única em 2.9. Para a lista de cada encaixe não crescer, saíram colheita da cabeça, calor dos braços, dízimo e experiência das pernas. Peça antiga que os tenha fica como está.
**No máximo 6 linhas na tela:** fixa, atributo, até 3 extras, glosa. O elemento da arma vem dentro da linha fixa, com o ícone: não ocupa outra.

### 2.2 Glosas (18)
**Gume**: arma, cabeça, braços. **Pano**: peito, pernas, pés. Até 6 vestidas; a mesma duas vezes não soma, vale a maior. Faixa = pior e melhor sorteio. As quatro **Rubricas** de elemento estão à parte, em 2.8. **•** = serve a qualquer classe.

| Glosa | Vai em | Muda o quê | Efeito | F |
|---|---|---|---|---|
| **Estouro em cadeia** | gume | Estalar | Quem cai pelo estouro também estoura: 40 a 60% do dano, raio 2 m, um salto só | 2 |
| **Osso que volta** | pano | Estalar | O lacaio estalado se ergue de novo em 5 a 3 s, uma vez a cada 10 s | 2 |
| **Brasa funda** | gume | Estalar | O chão do estouro queima por 4 s: 2 a 3,5 por segundo | 4 |
| **Lâmina larga** | gume | Avançar | Durante a ordem, golpe de lacaio pega mais 1, com 50 a 70% do dano | 2 |
| **Ordem que rende** | pano | Avançar | 3 quedas durante a ordem devolvem 40 a 60% da recarga | 2 |
| **À frente deles** | gume | Avançar | Durante a ordem, ele anda 15% mais rápido e bate 20 a 35% mais | 2 |
| **Fila sem fim** | pano | Cortejo | Cada queda tira 0,8 a 1,3 s da recarga dele | 2 |
| **Primeiro da fila** | gume | Cortejo | O primeiro que se ergue é de elite por 12 a 18 s | 4 |
| **Terceira badalada** • | gume | Golpe | O 3º golpe seguido (até 2 s entre eles) gira em volta toda: 150 a 190% do dano. Mão Fria: três lâminas em leque de 50° | 2 |
| **Mão que marca** | gume | Golpe | Quem ele acerta leva 25 a 40% mais dos lacaios por 4 s | 2 |
| **Ferro preso** • | pano | Golpe | Acertar lâmina presa ou gente presa devolve 2 a 4 de calor, uma vez por segundo | 2 |
| **Vento de volta** | pano | Sopro | Puxa 2 a 3 m para ele, em vez de deixar lento | 4 |
| **Geada que passa** | gume | Sopro | Quem cai lento ou preso deixa lentos, por 2 s, os que estão a 2 a 3 m | 4 |
| **Vala faminta** | gume | Vala | Cada queda dentro dela a prolonga em 0,4 a 0,8 s, até 3 s | 4 |
| **Linho pesado** | gume | Mortalha | No fim, estoura em 3 m com 40 a 60% do dano desviado (teto: 4 golpes dele) | 4 |
| **Dois de uma vez** | pano | Erguer | Ergue também o segundo corpo a até 3 m, com 50 a 80% da vida, pelo mesmo calor | 2 |
| **Colheita larga** | pano | Colher | Colhe todos os corpos a até 5 m, cada um rendendo 60 a 90% | 2 |
| **Última vela** | pano | Morte | O golpe que o mataria deixa 1 de calor, 2 s sem dano, e apaga metade do exército. Uma vez a cada 150 a 110 s; exige 2 lacaios ou nomes | 4 |

**Como se consegue:** no vale, 3 certas (uma à escolha entre 3 na **primeira** vez que cada cidade cai), 2 certas dos lugares (anta e arraial dão Lavrado) e umas 2 a 3 da sorte.
Primeira oferta: sempre Estouro em cadeia, Mão que marca e Dois de uma vez, uma para cada jeito. A escolhida entra no livro e já vem inscrita numa peça Marcada.

### 2.3 Peça ruim vira tinta
**Scriptorium**, na estante do mosteiro, fora de luta. Moeda única: **tinta**. Nada falha, e nada se destrói sem pedir.
| Ação | Efeito | Preço | F |
|---|---|---|---|
| **Raspar** (na bolsa, em qualquer lugar; hoje é "Desfazer") | Dá tinta, a **mesma experiência de hoje**, e a glosa vai para o Livro das Margens se for nova ou melhor | | 2 |
| **Raspar o que sobra** | De uma vez, as Simples e Marcadas que não melhoram nenhum dos quatro números da seção 2.4 | | 2 |
| **Inscrever** | Copia uma glosa do livro numa peça Marcada ou melhor. O livro não gasta. A glosa anterior sai da peça; se não está no livro, a tela avisa | 8 × nível | 2 |
| **Juntar** | 3 peças da **mesma raridade** viram 1 da seguinte: 3 Simples, 1 Marcado; 3 Marcados, 1 Lavrado; 3 Lavrados, 1 Relíquia. 3 Relíquias viram 1 Relíquia de encaixe e família à escolha. Nível = o menor das três; encaixe = o delas, se for igual, ou um dos três. As glosas vão antes para o livro. Joia só com joia | 1, 3, 20 e 20 × nível | 2 |
| **Emendar** | Escolhe 1 linha extra e troca por 1 de 3 sorteadas; pode ficar com a antiga. Depois, sempre a mesma linha da peça. **Ou troca a linha de atributo** pelo outro atributo do encaixe: sem sorteio, mesmo valor, e não conta como a linha emendada. **Ou troca o elemento da arma** por outro que ele já tenha tido | 4 × nível, +50% a cada vez (até 4 vezes o preço) | 6 |
| **Iluminar** | Até 4 graus: +5% em todas as linhas por grau, menos a de atributo | 6, 12, 20 e 30 × nível | 6 |
| **Passar a limpo** | A peça sobe 1 nível, até o do nível do Inverno aberto; mantém tudo. O atributo sobe 1. **Do 3 para o 4, ganha a linha de atributo**, e ele escolhe qual dos dois | 25 × nível novo | 6 |

Conta do vale: raspar 20 peças dá uns 70 de tinta, ou 3 a 4 inscrições. Peça boa nunca fica presa ao nível em que caiu.
**Juntar não rende tinta:** 3 Marcados raspados dão 6 por nível; juntos custam 3, e o Lavrado raspado dá 5. Uma Relíquia custa 3 Lavrados, ou umas 3 Vigílias. Peça travada ou vestida não entra.

### 2.4 Comparar no celular
- Quatro números, os mesmos na ficha e na peça, cada um com o seu atributo ao lado (2.5): **Golpe** (dano dele), **Exército** (contas × raiz de vida × dano do lacaio; 100 = nível 1 sem nada),
  **Poder** (dano do Estalar) e **Aguenta** (calor ÷ (1 − redução)).
- Ao tocar na peça: à esquerda a vestida, à direita a nova, e embaixo a **diferença** dos quatro, com seta e cor. Letra 27 ou mais. A diferença sai de vestir de mentira num `Heroi` copiado, não de pesos.
- **Ordem na peça:** fixa, atributo, extras, glosa. O atributo tem a cor e o ícone do número que sobe: "Punho +3 (3 a 4)". Os quatro números já o contam, com o limiar; se a troca faz passar ou perder um, a tela diz: "perde o Golpe cheio a cada 5".
- A linha da glosa aparece inteira. Se ela mexe em habilidade que ele não leva ou não serve ao Voto (Colheita larga com Procissão), fica cinza com o motivo.
- Seta na bolsa: verde se sobe o número principal do Voto (Procissão e Abade: Exército; Pira e Cova: Poder; Mão Fria e Silêncio: Golpe; sem Voto: a média), vermelha se desce.
- **Trava** (cadeado): peça travada ou vestida não é raspada. Bolsa de 12; **arca** de 24 no mosteiro (fatia 6).

### 2.5 Atributos
Quatro, de toda classe. Cada um manda num dos quatro números da ficha: quem lê a ficha já entende o atributo.
| Atributo | Número | Cada ponto acima de 10 | Com 25 | Com 40 |
|---|---|---|---|---|
| **Punho** | Golpe | +0,6% de dano do golpe | **Golpe cheio** a cada 8 pessoas acertadas | A cada 5 |
| **Saber** | Poder | +0,6% de habilidades e queimas | **Palavra cheia** a cada 4ª habilidade | A cada 3ª |
| **Voz** | Exército | +0,4% de dano e de vida dos lacaios | O 1º golpe de cada lacaio depois de se erguer ou de uma ordem sai **cheio** | E o seguinte também |
| **Fôlego** | Aguenta | +0,6% de calor máximo e 0,3% menos dano de elemento (2.8) | O 1º golpe que leva, a cada 20 s, vale metade | A cada 12 s |

- **Cheio** = +50% de dano, com brilho na mão antes de sair: ele escolhe em quem o gasta. Não gasta se não acerta ninguém.
- **Principal da classe:** cada ponto dá mais 0,15% a **todo** o dano, dele e dos mortos. O do necromante é o **Saber**. Classe nova só diz qual é o dela.
- **Peça de nível 1 a 3 não tem atributo**, e guardada não perde nada. Peça 4 vestida antes do nível 10 mostra a linha em cinza: acorda no 10.

**Atributo por encaixe.** Sorteio meio a meio entre os dois. Cada atributo sai em três encaixes: a mesma peça serve a builds diferentes.
| Encaixe | Um | Ou outro | Porque |
|---|---|---|---|
| **Arma** | Punho | Saber | Bate ou conjura |
| **Cabeça** | Saber | Voz | Pensa ou manda |
| **Peito** | Voz | Fôlego | O peito que canta e que aguenta |
| **Braços** | Punho | Voz | Bate ou aponta aos mortos |
| **Pernas** | Fôlego | Punho | Firma o pé |
| **Pés** | Saber | Fôlego | Conta os passos, ou anda mais |

| Nível | Peça | Joia (2 anéis, amuleto) |
|---|---|---|
| 4 | +2 | +2 |
| 5 | +2 a 3 | +2 |
| 6 | +3 a 4 | +3 |

**De onde vêm os pontos, no nível 30.** Todos começam em 10.
| Fonte | Antes | Agora | Quem decide |
|---|---|---|---|
| 6 peças | 0 | **21** (até 24) | Achado, entre dois; Emendar troca |
| 3 joias | 18 | **9** | Achado, entre os quatro |
| 5 cartões | 25 | **15** | Ele |
| Voto, do nível 10 em diante | 5 | **3** | O Voto: Voz (Procissão, Abade), Saber (Pira, Cova Rasa), Punho (Mão Fria, Silêncio) |
| **Total** | 48 | **48** (até 51) | |

O total não mudou: as peças ganharam o que joias, cartões e Voto deram. Por isso os inimigos também não mudam. Num atributo só cabem 40 pontos: **o máximo é 50, e o teto também**.

**Os limiares.** O segundo desce de 45 para **40**, porque já não se põe tudo num atributo só.
| Quer | Precisa de | Dá? |
|---|---|---|
| Nenhuma intenção | As 3 peças do mesmo atributo somam 10 ou 11 | Fica em 20 ou 21: **nenhum limiar por acidente** |
| Um em 25 | 15 pontos | Voto, 3 peças e 1 cartão; já no nível 12, com joia |
| Três em 25 | 45 dos 48 | Sim, com sorteio médio, se quase tudo for para eles e o Voto for um deles |
| Um em 40 | 30 pontos | Sim: Voto, 3 peças e mais 17 em cartões e joias. O que sobra não faz outro limiar |
| Um em 40 e outro em 25 | 45, bem arrumados | Só com as peças no máximo e o Voto num dos dois |
| Dois em 40 | 60 | Nunca |

### 2.6 Joias e selo
Só ícone, desenhado por código: nada no corpo, nada na página. Caem do Inverno em diante, no lugar de 1 peça em 5; têm raridade, nível (4 a 6), sorte e tinta como as outras.
| Espaço | Abre no nível | Linha fixa | Extras |
|---|---|---|---|
| **Anel**, 2 | 10 e 12 | +2 num atributo sorteado; +3 no nível 6 | Como a peça, de qualquer linha, com as de elemento de 2.9 |
| **Amuleto** | 15 | +2 num atributo sorteado; +3 no nível 6 | Igual. Lavrado ou Relíquia **leva uma glosa**, gume ou pano |
| **Selo** | 20 | Nenhuma | 1 extra, pelo valor do nível, e a marca de um conjunto |

Metade das joias Marcadas ou melhores é **de conjunto**: traz a marca, e em troca **um extra a menos**, e o amuleto fica sem glosa. A avulsa é sempre a alternativa.
**Fontes certas:** a casa grande e a Vigília de degrau 6 ou mais oferecem 1 joia entre 3. Na bolsa, aba própria com 12 lugares.

### 2.7 Conjuntos
Conta quem tem a marca, nos 4 espaços. **2 e 2** também vale: meio conjunto de cada. Cada um junta dois jeitos de lutar e serve a mais de um Voto.
| Conjunto | Puxa | Com 2 | Com 4 |
|---|---|---|---|
| **Do sineiro** | Procissão com Pira | Corpo dura 4 s a mais | A cada 6 corpos gastos, de qualquer jeito, o próximo Estalar sai sem gastar nada e sem recarga |
| **Da geada** | Mão Fria com Cova Rasa | +8% de dano em Descoberto | Golpe em quem queima prende por 0,8 s, uma vez a cada 6 s por pessoa |
| **Do cárcere** | Abade com Silêncio | 4% menos dano recebido | Com 3 lacaios ou menos em campo, cada conta vazia ou nome no livro dá +2% de dano a todos os dele, até 14% |
| **Do escrivão** | Mão Fria com Procissão | Lacaios batem 8% mais em quem ele acertou há até 3 s | Golpe dele que derruba faz todos os lacaios baterem já, uma vez a cada 4 s |
| **Da colheita** | Pira com Silêncio, ou sem Voto | Colher rende 12% mais | Colher dá +6% de dano a ele e aos lacaios por 8 s, até 3 vezes |

**Não é obrigatório porque:** vale de 5 a 12% contra a avulsa do mesmo nível, dentro do teto do grupo 6 (5.2); a avulsa tem mais um extra em cada joia e uma glosa no amuleto. O piloto mede os dois lados: conjunto de 4 entre 95 e 110% de quatro avulsas. Acima, baixar o bônus de 4.

### 2.8 Elementos
Todo dano tem **um** elemento. Sem Voto, Rubrica nem arma de elemento é osso, e nada muda no jogo de hoje.

| Elemento | De onde vem, na história | Estado que põe | Muda a luta porque |
|---|---|---|---|
| **Osso** | O báculo e os roçadores | Nenhum | Ninguém resiste a ele. É o que **quebra o gelo** |
| **Frio** | A mão direita sem calor; quem ele escreve acorda gelado | **Gelado:** 25% mais lento por 2 s. Conta como lento: abre o **Descoberto** | Abre a janela para bater mais forte |
| **Fogo** | A tinta é cinza das velas de finados; o castiçal do ofício de trevas é arma dele | **Em chamas:** mais 30% do golpe, ao longo de 3 s | Acender e sair de perto |
| **Raio** | A trovoada da serra procura ferro: a campainha, a ponteira de pá, a corrente do livro | Nenhum: **salta** para mais 1 pessoa a até 3 m, com 30% do dano | Procurar gente junta e água |
| **Podridão** | A terra das covas da peste. Apodrece cabo, corda e pano, **nunca a pessoa** | **Mofo:** bate 15% mais fraco por 4 s. Se cai, passa a quem está a 2 m, uma vez | Aguentar mais, e preparar o fogo |
| **Luz**, só deles | O sino, o lume, a reza | Lacaio 25% mais lento por 3 s. Nele, só o dano | Obriga a calar o sino primeiro |

**História conferida** (`personagens/venancio-cardo/roteiro.md`, "Os elementos", no branch de Personagens):
- **Raio:** num dia de cheia a trovoada procurou o ferro dele, a mão que não sente não largou, e um resto ficou. Por isso há raio com céu limpo. Depois dele, fica surdo um tempo: só história, sem efeito no jogo. A campainha não toca.
- **Falas:** "Não sou eu que o mando. Passa por mim primeiro, e vossa mercê estava perto." Antes do nível 6 do Inverno: "Fala mais alto, Tomé. É do trovão. Diz outra vez."
- **Fogo em Erguer ou nos lacaios:** a brasa fica na lâmina da roçadoura. O lacaio não arde.
- **Cor do raio:** branco com borda amarelo-pálida, não lilás (confunde com a luz violeta do nível 6). O Artista confere ao lado da luz dos camponeses; a forma quebrada é que distingue.

**Regras curtas**
- **Preço:** golpe ou habilidade de elemento bate 10% menos na hora; o estado devolve. Vale para Voto, arma e Rubrica. O Sopro já nasce Frio, com o número que tem.
- **Quando pega:** habilidade, na hora. Golpe dele ou de lacaio, no 2º acerto na mesma pessoa em 4 s. Chão que queima ou apodrece, depois de 1 s dentro.
- **Um estado por pessoa.** O novo toma o lugar do velho, ou combina com ele. Nunca soma consigo: renova o tempo. Em chefe dura metade.
- "**Queima**", neste documento, é dano por segundo de qualquer elemento. Em chamas conta como uma das 2 permitidas por pessoa.

**Quatro combinações**
| Junta | Dá | Limite |
|---|---|---|
| **Molhado + raio** | Salta para 2 pessoas a até 4 m, e não 1 a 3 m | Molhado: dentro de água ou à chuva, e 4 s depois |
| **Gelado + golpe pesado** (Estalar, Carga, golpe cheio) | **O gelo quebra:** 40% do golpe a 2 m em volta. O gelo acaba | Uma vez a cada 6 s por pessoa. O golpe que gelou não quebra |
| **Mofo + fogo** | **Fogo-fátuo:** estoura em 2,5 m com 50% do golpe. O mofo acaba | Conta nos 4 estouros por segundo |
| **Gelado + fogo**, qualquer ordem | O gelo derrete: nem lento, nem em chamas. Fica Molhado, pronto para o raio | Estalar de fogo derrete, não quebra |

Combinação não põe estado nem acende outra. Molhado também corta Em chamas a metade. O que cada evento faz aos elementos está em `eventos.md`, 2.4.

**Como se muda de elemento: a Rubrica.** É uma glosa, em qualquer gume ou pano: ocupa o lugar de outra, e esse é o custo. Ao inscrever, ele escolhe **uma** habilidade, e ela passa a ser daquele elemento.
| Rubrica | Também dá (faixa) | Certa em |
|---|---|---|
| **Mão morta** (Frio) | Gelado dura mais 0,5 a 1 s | 1ª vitória no Nevão |
| **Vela de finados** (Fogo) | Em chamas tira mais 5 a 10% do golpe | 1ª vitória na Queimada |
| **Ferro de trovoada** (Raio) | O salto leva mais 5 a 10% do dano | 1ª vitória na Cheia |
| **Terra de peste** (Podridão) | Mofo enfraquece mais 3 a 5% | 1ª vitória no Transbordo |

- Serve em: Golpe, Erguer, Avançar, Estalar, Cortejo, Sopro, Vala, Mortalha. A Mortalha põe o estado em quem bate nele. Uma por habilidade; a mesma Rubrica pode ir em duas habilidades.
- **Lacaio com elemento:** em Erguer, todos os que ele erguer; em Cortejo, os do Cortejo; em Avançar, todos enquanto dura a ordem. A mais recente manda.
- **Quem manda no elemento de uma habilidade:** a Rubrica posta nela; senão a arma, só no Golpe; senão o Voto; senão osso. O preço de 10% paga-se uma vez.
- **Rubrica vale mais que Voto.** Pira com Ferro de trovoada no Estalar é uma **Pira de raio**: mesmo Voto, mesmos nós, outra luta. Trocar de habilidade é de graça no marco. Quem venceu o evento antes de a Rubrica existir recebe-a ao abrir.

| Build de elemento | Como se monta | O que nasce |
|---|---|---|
| **Trovoada** | Pira; Ferro de trovoada em Estalar e Golpe | Corpo estoura, o raio salta. Procura o rio e a chuva |
| **Lascas** | Mão Fria; Estouro seco sem Rubrica | A lâmina gela, o Estalar de osso quebra |
| **Fogo-fátuo** | Cova Rasa; Vela de finados no Estalar | O chão apodrece todos, um estouro acende |
| **Fila gelada** | Procissão; Mão morta em Erguer; Carga | O exército deixa todos Descobertos |

**Fraqueza e resistência: vê-se no que a pessoa traz.** Fraco: +25%. Resiste: −20%. Nunca imune, e **o estado pega sempre**.
| Traz | Quem | Fraco a | Resiste a |
|---|---|---|---|
| **Palha e lã solta** | Ceifeira, Forcado, Corredeira; a Caseira, Constança Gil | Fogo | Raio |
| **Madeira e corda** | Lenhador, Ajudante, Arqueira, Capataz; Estêvão Gil | Podridão | Frio |
| **Calor de casa** (avental, forno) | Vizinha, Padeira; a Fornada | Frio | Fogo |
| **Ferro** | Miliciano, o Cravo, o Almotacé | Raio | Podridão |
| **Reza** | Rezadeira | – | – |

**Mistura de gente, pelas chances de hoje em `rpg.json`:** quanto cada elemento ganha ou perde, em média, no que foi convertido.
| Força da cidade | 0 | 1 | 2 | 4 | 7 |
|---|---|---|---|---|---|
| Frio | −1% | 0 | −2% | −3% | −4% |
| Fogo | −1% | 0 | +4% | +4% | +6% |
| Raio | −4% | −5% | −5% | −3% | −3% |
| Podridão | +12% | +11% | +8% | +7% | +5% |

- **Cidade não tem tabela própria:** quem está nela e o chão decidem. Os chefes orientam: a Caseira teme fogo, Estêvão podridão, o Almotacé e o Cravo raio. Em Vilar há o rio, para molhar.
- **Do Inverno 2 em diante a cidade se prepara:** se 45% do dano na conquista anterior foi de um elemento (osso não conta), um terço das pessoas troca a sua resistência por esse, com o ícone à vista. Um recado avisa antes.

**Neles contra ele**, só do Inverno 1 em diante; o vale de hoje fica igual.
| Elemento | Quem o usa | O que faz | Como se livra |
|---|---|---|---|
| **Fogo** | Padeira, Fornada, o Cravo; a frente da Queimada | O golpe inteiro é Fogo, e mais 20% em 3 s, nele ou no lacaio | **Colher apaga**; água corta a metade |
| **Luz** | Rezadeira; anel dos Sinos, do Carro e da torre de Vilar | Atrasa lacaio 25% por 3 s; o golpe dela é Luz | Interromper, cortar a corda |
| **Raio** | Trovoada; a Cheia | Risco no chão por 1,2 s, dos dois lados, 20 de dano × o do Inverno. Procura o Ferro mais perto | Sair do risco, ou levar um Miliciano até lá |

**Cada cidade tem o seu, no Inverno**, com o ícone no mapa antes de marchar:
| Casal | Vilar | Pedralva |
|---|---|---|
| **Fogo:** Padeira sai com o dobro da chance | **Luz:** a torre dá um anel a cada 30 s, até o dobre | **Fogo e Luz:** o Cravo na praça, uma Rezadeira por emboscada par |

**Como se lê:** forma e som primeiro, cor depois. O vermelho-alaranjado e o âmbar em área fechada no chão são **só** aviso inimigo; o anel azul é a ordem dele; o verde-água é a luz dos mortos.
| Elemento | Forma no corpo | Cor | Ícone | Som |
|---|---|---|---|---|
| Osso | Lascas que caem | Marfim | Osso | Estalo seco |
| Frio | Cristais de ponta nos pés, parados | Branco, borda azul | Estrela de 6 pontas | Vidro fino |
| Fogo | Línguas que **sobem** e fumo escuro | Centro creme, ponta vermelho-escura | Chama | Sopro e crepitar |
| Raio | Risco quebrado entre duas pessoas, 0,15 s | Branco, borda amarelo-pálida | Ziguezague | Chicote curto |
| Podridão | Tufos redondos, baixos. **O único que não brilha** | Oliva fosco | Três bolas | Madeira que cede |
| Luz | Anéis finos que abrem | Creme | Sino | Sineta |

- Nenhum elemento dele desenha área fechada no chão: fogo no chão é cinza preta com brasas soltas, sem contorno. Fogo não escorre nem pinga: não pode parecer sangue.
- Sobre a barra de vida, 1 ícone de 28: o estado. Ao apontar para alguém, ao lado, a fraqueza com seta para cima e a resistência com seta para baixo. Acertar na fraqueza soa mais grave.
- O ícone do elemento aparece também no canto do botão da habilidade.

### 2.9 Elemento nas peças
**Arma de elemento.** Uma arma em cada três nasce com um dos elementos já abertos. O golpe comum dele passa a ser desse elemento; as habilidades, não.
| Arma | Nome | Na cabeça do cajado | Desde a fatia |
|---|---|---|---|
| Fogo | Báculo ou Vara **de brasa** | Línguas curtas que sobem | 1 |
| Frio | **de geada** | Cristais parados e névoa que cai | 1 |
| Raio | **de trovoada** | Risco que salta entre as pontas, a cada 2 s | E3 |
| Podridão | **de cova** | Tufos foscos, sem brilho | 4 |

- **Certa, no nível que for:** a 1ª cidade tomada oferece brasa **ou** geada, Marcada, no nível de peça dela. Quem já tem o vale tomado escolhe ao abrir. Não espera o nível 10.
- O brilho é feito por código, 1 desenho, por cima do crânio e do anel de osso, que continuam verde-água. Nenhum modelo novo.
- **Convive assim:** Mão Fria com arma de brasa solta **lâmina de fogo**. Rubrica no Golpe vence a arma. Arma de brasa com Ferro de trovoada no Estalar: golpe de fogo, estouro de raio.
- Troca o elemento, não a força: fogo 105%, raio 108%, frio 90% mais o Descoberto que abre, podridão 90% e apanha menos, sobre o golpe comum.

**Dano de um elemento.** "+13% de dano de fogo (10 a 18)", numa peça de nível 5. Só conta no que é daquele elemento; soma no grupo 1. Metade das vezes sai de um elemento que ele usa. Contra o "+% de dano" comum: vale mais em menos coisas.

**Resistência a um elemento.** Existem **três**, porque são três os que o ferem.
| Resistência | Serve em | Também |
|---|---|---|
| **Fogo** | Casal, Pedralva; trama do forno e a Fornada; Queimada | Em chamas tira menos, na mesma parte |
| **Luz** | Vilar, Pedralva; Romaria, Sinos, Carro do Sino | **O lacaio atrasa menos**, na mesma parte |
| **Raio** | Cheia, trovoada | O lacaio atingido também leva menos |

Frio e podridão ninguém usa contra ele: essas resistências não existem, nem como peça vazia. Se um inimigo novo as trouxer, entram com ele.
- **Conta:** `golpe × (1 − menos dano recebido) × (1 − resistência)`. Resistência = a do elemento + a geral (Fôlego, até 12%, e o extra de joia).
- **Tetos:** 50% por elemento, 20% a geral, 60% as duas juntas. Com os 35% de redução, passa sempre pelo menos **26% do golpe**: nunca imune.
- **Na ficha, uma linha:** chama, sino e ziguezague, cada um com a sua percentagem. O ícone só aparece depois de o elemento existir para ele. O Aguenta não a conta; a comparação mostra o ícone que mudou.

**Duas peças que combinam.** Peça "é" do elemento da arma, da Rubrica ou da linha de dano que traz; resistência conta para o Fogo e o Raio. Vale **um par igual e um par misto**, os que ele escolher na ficha. Três peças não dão mais que duas.
| Par igual | Dá | Par misto | Dá |
|---|---|---|---|
| Fogo | Em chamas tira mais 5% do golpe | **Frio e fogo** | O gelo que derrete solta vapor: 25% do golpe, a 2 m |
| Frio | Gelado dura mais 0,5 s | **Frio e raio** | Gelado conta como Molhado para o raio, mesmo em terra seca |
| Raio | O salto chega 1 m mais longe | **Podridão e fogo** | Fogo-fátuo chega a 3 m, e não 2,5 |
| Podridão | Mofo passa 1 m mais longe | **Raio e podridão** | O salto leva o Mofo consigo |

Conjunto é só de joia e muda o jeito de jogar; par é de qualquer peça e só facilita o estado. A joia de conjunto pode entrar num par pela linha que traz. O alcance dos eventos (`eventos.md`, 2.4) soma com o par.

**Tabela única.** Uma peça mostra 1 fixa, 1 atributo (nível 4 a 6), até 3 das duas últimas colunas, e a glosa.
| Encaixe | Fixa: número ou jeito | Atributo | Linhas de elemento | Outras linhas |
|---|---|---|---|---|
| **Arma** | Dano, ou habilidades; **pode ter elemento** | Punho, Saber | Dano de um elemento | Dano, dano de lacaio, habilidades, alcance, dano em preso |
| **Cabeça** | Dano de lacaio, ou golpe depois de habilidade | Saber, Voz | Dano de um elemento | Dano, dano de lacaio, habilidades, dízimo, calor por queda, duração |
| **Peito** | Calor, ou lacaios que respondem | Voz, Fôlego | Resistência a um | Calor, vida de lacaio, dízimo, colheita, calor por queda, menos dano |
| **Braços** | Vida de lacaio, ou gesto mais rápido | Punho, Voz | Dano de um elemento | Dano, dano e vida de lacaio, habilidades, alcance, dano em preso |
| **Pernas** | Menos dano, ou pé firme | Fôlego, Punho | Resistência a um | Calor, vida de lacaio, colheita, recarga, menos dano |
| **Pés** | Recarga, ou passo rápido | Saber, Fôlego | Resistência a um | Recarga, experiência, duração, dano em preso |
| **Anel** (2) | Só o atributo | Qualquer | Dano de um, resistência a um, a todos | Qualquer das acima |
| **Amuleto** | Só o atributo | Qualquer | Resistência a todos | Qualquer das acima |
| **Selo** | A marca do conjunto | – | – | 1 qualquer |

## 3. Builds
Seis Votos, seis jeitos de lutar. A linha "8 pontos" já funciona no vale, só com nós: **nenhuma peça é exigida**. As glosas estão em ordem de ajuda, e qualquer uma pode sair do livro. "+1" = um grau além do grátis. Do nível 10 em diante, some-se:

| Voto | Atributo | Conjunto que ajuda | Letra dobrada que rende |
|---|---|---|---|
| **Procissão** | Voz, depois Saber | Do sineiro, do escrivão | Cortejo: de guerra e Despedida |
| **Abade** | Voz e Fôlego | Do cárcere | Avançar: Cerco e Roda |
| **Pira** | Saber | Do sineiro, da colheita | Estalar: largo e seco |
| **Cova Rasa** | Saber e Fôlego | Da geada | Vala: larga e funda |
| **Mão Fria** | Punho e Saber | Da geada, do escrivão | Sopro: Geada e longo |
| **Silêncio** | Punho e Fôlego | Do cárcere, da colheita | Mortalha: repartido e gela |


**Procissão: a fila que não para**

| | |
|---|---|
| 8 pontos (fatia 1) | Fio novo 2, Carga, **Voto da Procissão**, Ossos fortes 1, Dízimo maior 1, Cortejo +1, Cortejo de guerra |
| 29 pontos | Fio novo 2, Carga, **Voto da Procissão**, Ossos fortes 2, Dízimo maior 3, Cortejo +2, Cortejo de guerra, Passo junto 3, Toque de avançar +2, Ossos teimosos 3, Livro cheio 3, Brasa guardada 2, Osso limpo 3, Pano grosso 1 |
| Glosas | Dois de uma vez, Lâmina larga, Fila sem fim, Mão que marca |
| Peças | Capuz, Cilício, Braçais; dano e vida de lacaio, dízimo |
| Como se joga | Anda atrás da fila e aponta com Avançar. Nunca para para erguer. Cortejo quando a fila encolhe |
| Ponto fraco | Sem colher: se todos os lacaios caem, não há de onde tirar calor. Rezadeira |

**Abade: três que valem dez**

| | |
|---|---|
| 8 pontos (fatia 4) | Ossos fortes 2, Cerco, **Voto do Abade**, Passo junto 3, Toque de avançar +1 |
| 29 pontos | Ossos fortes 2, Cerco, **Voto do Abade**, Passo junto 3, Toque de avançar +2, Fio novo 2, Mortalha 3, Linho repartido, Pano grosso 2, Último calor 2, Dízimo maior 1, Ossos teimosos 3, Sopro frio 3, Geada, Brasa guardada 2 |
| Glosas | Lâmina larga, À frente deles, Última vela, Ordem que rende |
| Peças | Cilício, Braçais, Grevas; vida de lacaio, redução |
| Como se joga | Cerco puxa todos para os três; ele bate por trás e cuida para nenhum cair |
| Ponto fraco | Perder um dói, e Estalar é quase proibido |

**Pira: ninguém fica para enterrar**

| | |
|---|---|
| 8 pontos (fatia 1) | Cinza fina 2, Estouro largo, **Voto da Pira**, Estalar ossos +1, Brasa guardada 1, Osso limpo 1, Cortejo curto |
| 29 pontos | Cinza fina 2, Estouro largo, **Voto da Pira**, Estalar ossos +2, Brasa guardada 2, Osso limpo 3, Cortejo curto, Cova que paga 3, Mão aberta 2, Mão pesada 2, Passo leve 2, Cortejo +2, Vala aberta 3, Vala larga, Pano grosso 2 |
| Glosas | Estouro em cadeia, Colheita larga, Ferro preso, Brasa funda |
| Peças | Vara de cinza, Mangas, Hábito, arma de brasa; habilidade, alcance, calor |
| Como se joga | Derruba o primeiro com golpe, estoura o corpo no meio dos outros, repete. Guarda um corpo para o grupo seguinte |
| Ponto fraco | O primeiro corpo demora; o calor vai embora a cada estouro. Chefe sem ajudantes |

**Cova Rasa: o chão é dele**

| | |
|---|---|
| 8 pontos (fatia 4) | Cinza fina 2, Vala aberta 1, **Voto da Cova Rasa**, Brasa guardada 1, Terra pesada 2, Vala larga |
| 29 pontos | Cinza fina 2, Vala aberta 3, **Voto da Cova Rasa**, Brasa guardada 2, Terra pesada 3, Vala larga, Mão aberta 2, Sopro frio 3, Geada, Mão pesada 1, Passo leve 2, Estouro que prende, Estalar ossos +2, Osso limpo 3, Pano grosso 2 |
| Glosas | Vala faminta, Vento de volta, Geada que passa, Brasa funda |
| Peças | Vara de cinza, Mangas, Sandálias; habilidade, duração, alcance |
| Como se joga | Deixa os corpos onde caem, recua para o meio deles e prende o grupo ali |
| Ponto fraco | Campo aberto e inimigo que não persegue; poucos lacaios |

**Mão Fria: o escrivão de longe**

| | |
|---|---|
| 8 pontos (fatia 1) | Mão pesada 2, Cerco, **Voto da Mão Fria**, Mão certa 2, Passo leve 2 |
| 29 pontos | Mão pesada 2, Cerco, **Voto da Mão Fria**, Mão certa 2, Passo leve 2, Sopro frio 3, Sopro longo, Vigília longa 3, Ossos fortes 2, Passo junto 3, Toque de avançar +2, Pano grosso 2, Último calor 2, Fio novo 2, Brasa guardada 1 |
| Glosas | Terceira badalada, Mão que marca, Ferro preso, Vento de volta |
| Peças | Báculo, Coifa, Botas; dano, dano em presos, calor por queda |
| Como se joga | Os lacaios seguram; ele mantém 5 m e alinha três numa lâmina só |
| Ponto fraco | Cercado, gasta calor e bate fraco. Linha fechada |

**Silêncio: o frade sozinho**

| | |
|---|---|
| 8 pontos (fatia 4) | Pano grosso 2, Mão pesada 2, Sopro frio 1, **Voto do Silêncio**, Geada, Mão certa 1 |
| 29 pontos | Pano grosso 2, Mão pesada 2, Sopro frio 3, **Voto do Silêncio**, Geada, Mão certa 2, Vigília longa 3, Último calor 2, Mortalha 3, Linho que gela, Brasa guardada 2, Vala aberta 3, Vala que segue, Osso limpo 3 |
| Glosas | Terceira badalada, Ferro preso, Última vela, Linho pesado |
| Peças | Báculo, Coifa, Grevas; dano, redução, calor por queda |
| Como se joga | Enche o livro de nomes, entra sozinho, sai do aviso e bate na lâmina presa |
| Ponto fraco | Quatro em cima dele. Cada tropeço o enfraquece |

### Contra as cidades
| | Casal: a corrida | Vilar: a linha | Pedralva: a emboscada |
|---|---|---|---|
| **Procissão** | Sofre no começo: 3 lacaios | Comum | **Brilha:** manda a fila na frente |
| **Abade** | Comum | **Brilha:** aguenta o golpe junto | Sofre se a Rezadeira solta um dos 3 |
| **Pira** | Comum | **Brilha:** estouro abre a linha (com os 8 s de espera) | Comum: beco junta gente, mas falta corpo no início |
| **Cova Rasa** | Sofre: gente espalhada | Comum: corpo na boca da ponte | **Brilha:** o beco segura todos na queima |
| **Mão Fria** | **Brilha:** pega a mensageira de longe | Sofre: a linha fechada quebra a lâmina; dê a volta | Comum: rua reta ajuda, cerco atrapalha |
| **Silêncio** | **Brilha:** rápido, ninguém para erguer | Comum: a janela é dele | Sofre: sem isca, a não ser com Avançar |

O Voto só vem no nível 5: no Casal em primeiro ninguém o tem. A coluna do Casal vale para quem vai lá depois, e no Inverno.
**Hábito** (`defesas.md`, 3): lâmina fria conta como `golpe`; queima, Vala, Sopro e estouro de corpo contam como `estalar`. As respostas de hoje servem.

### Combinações entre elas
Voto só há um, mas nós e glosas atravessam os ramos.
| Mistura | Chave | O que nasce |
|---|---|---|
| **Fila que estoura** | Procissão, Osso que volta, Estouro em cadeia | O corpo se ergue sozinho, estala e volta |
| **Vala acesa** | Cova Rasa, Vala funda, Vento de volta | Junta, prende e queima no mesmo lugar |
| **Lâmina e marca** | Mão Fria, Mão que marca, Fio novo | Ele marca de longe, o exército termina |
| **Gigantes de gelo** | Abade, Sopro com Geada, Lâmina larga | Presos em volta de três que batem em arco |
| **Brasa do frade** | Pira, Terceira badalada, Colheita larga | De perto, alternando golpe, estouro e colheita |
| **Livro que cobra** | Silêncio, Linho pesado, Última vela | Aguenta, devolve tudo e escapa uma vez |
| **Vala no peito** | Silêncio, Vala que segue, Da geada 2 e do cárcere 2 | Entra no meio, e todos à volta ficam lentos e Descobertos |
| **Fila que se despede** | Procissão, Cortejo dobrado, Do sineiro 4 | A fila passa do teto, bate forte e estoura no fim |

## 4. Depois de zerar
**Por que voltar:** build nova para provar, glosa que falta, Inverno mais fundo, degrau mais fundo, e um mundo que não para: **levas** de gente nova, **eventos** que mudam a cara do mapa e **Cadernos**, a nossa temporada (`eventos.md`). A campanha acaba; a guerra, não. **Na história:** é sempre o **mesmo Inverno, que não acaba**. Ele torna a abrir o livro na primeira folha e relê: as casas estão outra vez de pé,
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
- **Rol do Inverno**, 5 tarefas, uma peça Lavrada cada e, com as 5, uma glosa à escolha entre 3: tomar uma cidade sem cair; cortar ou apagar uma trama; 3 lugares do campo; um chefe em 60 s ou menos; uma Vigília com 2 regras ruins (até a fatia 5: tomar as três cidades).

### 4.3 Vigílias
**Onde:** na estante, **três páginas** à escolha, cada uma com chefe, regra boa e regras ruins à vista. Trocar as três: 5 de tinta. Sem chave para entrar.
**Motor:** o mesmo dos subterrâneos da Resistência, que nasce na Lapa (R3). Tema **cripta** desde o início; **gruta** e **adega** entram depois de vencida a casa.
**Como é:** uma região pequena (`expansao.md`, 4), 4 salas de 12 a 18 m e a do chefe. 6 a 8 pessoas por sala, 30 a 40 no total, 3 a 5 min. O exército entra.
**Morrer:** volta à porta da sala em 2 s, com 3 emprestados; na 3ª queda a página se fecha, sem perder nada. **Relógio:** nenhum; quem fecha em menos de 4 min sobe 2 degraus em vez de 1.
**Prêmio:** 3 peças (1 Lavrada), tinta 10 + 3 × degrau, 1 glosa da lista do chefe em 35% das vezes, certa na 3ª vitória seguida.

**Degraus:** começa no 1; escolhe-se qualquer um até o maior aberto. O 3 vale o Inverno 1, o 6 o 2, até o 18 (Inverno 6), com o meio em linha reta. Do 19 em diante: vida × 1,06 e dano × 1,04 por degrau. Não tem fundo; a tela guarda o recorde por Voto.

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

Nunca saem juntas: Duas portas e Casa cheia; Terra dura e Covas abertas. Nenhuma regra proíbe um Voto, e pelo menos uma das três páginas não tem regra que **fere** o Voto atual:
Terra dura fere Pira e Cova Rasa; Osso leve e Boca que chama, Procissão e Abade; Noite curta, Mão Fria; Pé firme e Vizinho em pranto, Silêncio.

### 4.4 Chefes
Os quatro que existem; os líderes das casas da Resistência entram na lista depois de vencidos. Cada um entrega mais um tipo de glosa: é o motivo de procurar aquele.
| Chefe | Segundo truque, do Inverno 3 (ou degrau 9) em diante | Glosas dele |
|---|---|---|
| **A Caseira** | Uma Vizinha corre para o ferro a cada 20 s; se chega, entra gente | Erguer, Colher, Cortejo |
| **Estêvão e Constança Gil** | Com metade da vida, 4 dos deles formam linha por 12 s | Golpe, Sopro |
| **O Almotacé e o Cravo** | Ordem com 14 m, e 4 saem das portas atrás do Venâncio | Avançar, Mortalha |
| **Domingos** (só em Vigília) | A tenaz prende também um lacaio; estouro a até 3 m o faz largar | Estalar, Vala, Morte |

Se a lista do chefe ainda não tem glosa construída, sai qualquer uma. Reforço de truque entra nos 8 vivos: sem vaga, espera.

### 4.5 Necrológio (depois do nível 30)
- A cada 4.000 de experiência (+3% por linha já escrita), 1 **linha**. Máximo 50.
- **Duas páginas abertas** entre quatro. Cada uma é uma grade de **5 × 5**, célula de 100, entrando pela borda e seguindo para o lado, em cima ou embaixo.
- 20 células comuns: +1% (alternando os dois campos da página). 4 cantos: +3%. O **centro** muda uma regra.

| Página | Campos | Centro |
|---|---|---|
| **Coro** | dano e vida de lacaio | Com mais de 2 lacaios, o dízimo também cura cada um em 3 de vida |
| **Cinzas** | habilidade, calor máximo | A cada 5 corpos gastos, a próxima habilidade sai sem custo e sem recarga |
| **Capítulo** | dano, dano em presos | Derrubar alguém de lâmina presa solta uma lâmina de 4 m para trás dele |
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

## 5. Equilíbrio
### 5.1 A conta
Modelo tirado das medidas de `combate.md`, 4 (0,5 golpe por segundo em 1,29 alvo; 5,4 lacaios de pé; Estalar a cada 10 s). Dano por segundo sem nível nem peça. **É previsão; quem manda é o piloto.**
| Build | Golpe | Lacaios | Habilidade | Queima | Total | Contra a referência |
|---|---|---|---|---|---|---|
| Sem Voto (hoje) | 9,7 | 8,5 | 9,2 | | 27,4 | 100% |
| Procissão | 7,5 | 11,8 | 9,2 | | 28,6 | 104% |
| Abade | 9,7 | 16,3 | 0 | | 26,0 | 95%, e aguenta mais |
| Pira | 8,1 | 5,0 | 15,7 | | 28,8 | 105% |
| Cova Rasa | 8,7 | 6,0 | 6,6 | 9,4 | 30,7 | 112% |
| Mão Fria | 13,0 | 7,7 | 9,2 | | 29,9 | 109% |
| Silêncio (7 nomes) | 23,8 | 0 | 7,0 | | 30,8 | 113%, e apanha mais |

**Com elementos** (2.8), pela mesma conta, contra alvo comum. A coluna Total de cima ainda não os tem. Supõe metade do fogo aproveitada, porque a pessoa cai antes; 60% de saltos com alguém perto; Gelado em 40% dos golpes.
| | Conta | Total | Contra a referência |
|---|---|---|---|
| Pira, Fogo | 15,7 × (0,9 + 0,3 × 0,5) | 29,6 | 108% |
| Mão Fria, Frio | 13,0 × 0,9 × (1 + 24% × 0,4) | 29,7 | 108% |
| Cova Rasa, Podridão | 9,4 × 0,9 | 29,8 | 109%, e apanha menos |
| Sem Voto, Raio em Golpe e Estalar | 18,9 × (0,9 + 0,3 × 0,6) | 28,9 | 106% |
| O mesmo, tudo Molhado | 18,9 × (0,9 + 0,3 × 1,2) | 32,3 | 118% |
| Sem Voto, arma de brasa | 9,7 × 1,05 | 27,9 | 102% |
| Sem Voto, arma de geada | 9,7 × 0,9 × (1 + 24% × 0,4) | 27,3 | 99% |
| Pira, arma de brasa | mais 8,1 × 1,05 | 30,0 | 109% |
| Mão Fria, arma de brasa | 13,0 × 1,05 | 30,5 | 111% |

**Vestir tudo de um elemento**, no nível 30: 5 linhas de dano de fogo dão 77% no grupo 1, onde já há uns 360%. Contra 5 linhas de dano comum (54%), rende 5% mais no que é de fogo e nada no resto. Contra gente do forno perde 20%. Não vira obrigação.
**Resistência**, nível 6: cada linha dá 11 a 18%. Quatro linhas chegam aos 50%. Supondo 1 golpe em 7 de elemento na mistura comum, a linha vale um pouco menos que "menos dano recebido"; numa Queimada ou trama do forno, corta a metade. **É preparo, não obrigação:** o Inverno mede-se com resistência zero.


Fraqueza só no que se converteu: a Pira só contra palha vai a 123%; só contra calor de casa, a 96%. É o prêmio de escolher o lugar. A meta de 120% mede-se na mistura de gente, não no melhor caso (2.8). A tabela do nível 30, abaixo, conta os elementos de nascença do Voto, mas não arma nem linhas de elemento.

**Poder ao longo do tempo** (previsto, contra o de Pedralva hoje: nível 6, peça 2; 60% dos pontos de atributo em dano e 40% em Fôlego; sem conjunto). Conta refeita com atributo nas peças: a diferença ficou em 3% ou menos em cada linha, e **a tabela do Inverno não muda**. Supõe as 6 peças no nível da linha; no 12 é provável ter 3 ou 4, e uns 16 a 18 pontos.
| Nível | Peça | Pontos de atributo | Dano dele | Aguenta | Vida do lacaio |
|---|---|---|---|---|---|
| 9 | 3 | 0 | 1,4 | 1,2 | 1,3 |
| 12 | 4 | 22 | 2,0 | 2,1 | 1,6 |
| 16 | 4 | 27 | 2,8 | 2,3 | 1,8 |
| 20 | 5 | 33 | 3,6 | 2,8 | 2,1 |
| 24 | 5 | 33 | 4,0 | 3,0 | 2,5 |
| 28 | 6 | 45 | 5,1 | 3,6 | 2,9 |
| 30 | 6 | 48 | 5,6 | 3,8 | 3,0 |

**Builds no nível 30**, com sorteio médio nas peças e a melhor repartição que os encaixes permitem, contra a referência também na melhor dela. Já com os elementos de nascença; sem Letras novas nem conjuntos:
| | Procissão | Abade | Pira | Cova Rasa | Mão Fria | Silêncio |
|---|---|---|---|---|---|---|
| Fôlego em 25 | 108% | 100% | 114% | 114% | 112% | **121%** |
| Tudo em dano | 106% | 101% | 115% | 114% | 110% | **124%** |

A referência não tem Voto, e por isso tem 3 pontos a menos. Peças no máximo mudam até 3 pontos.
**Silêncio passa da meta**, como antes, e agora também com Fôlego. A causa é o Voto, não o atributo: a 3% por nome, em vez de 4, fica em 114 e 117%. Se o piloto confirmar, é essa a correção.
**Repartir ou concentrar:** contra três atributos iguais, a melhor repartição rende de 0 a 9% a mais, conforme a build. O misto não fica para trás; o especialista ganha um pouco.

### 5.2 Grupos de dano e tetos
**Dentro do grupo soma; entre grupos multiplica.** A ficha mostra os sete, em linhas. Pôr tudo num só rende cada vez menos.
| # | Grupo | O que soma nele | Teto |
|---|---|---|---|
| 1 | **Base** | Nível, peças, extras de dano | |
| 2 | **Página** | Nós da árvore | |
| 3 | **Atributo** | Pontos acima de 10; o principal da classe | 50 |
| 4 | **Descoberto** | Só contra preso, lento ou lâmina presa: Mão certa, extras, Da geada | +60% |
| 5 | **Cheio** | O golpe forte que se conta | +50% |
| 6 | **Regra** | Voto × Letra × Glosa × conjunto × elemento contra a pessoa (aqui dentro também multiplicam) | 2,5 vezes |
| 7 | **Necrológio** | As duas páginas | +32% |

**Descoberto** é o nosso "vulnerável": já existe, vê-se no corpo do inimigo, e quem o abre é o jogador.
**Por que não há crítico por sorte:** ele dá meio golpe por segundo e derruba em 3 ou 4. Com tão poucos golpes, sorte é ruído. Contado e à vista, o Cheio vira escolha: gastar já, ou guardar para o chefe Descoberto.
Vida e redução não têm grupos: somam, com os tetos abaixo. A resistência multiplica depois da redução.
**Elemento não é grupo novo:** Gelado abre o 4; "dano de um elemento" soma no 1; preço, fraqueza e resistência entram no 6. O que o estado tira (chamas, salto, gelo quebrado, fogo-fátuo) é parte de um golpe já calculado: não passa outra vez pelos grupos.

| Campo | Teto | Campo | Teto |
|---|---|---|---|
| Menos dano recebido, tudo somado | 35% | Alcance | +40% (3 m vira 4,2) |
| Recarga | 40%, e nunca abaixo de 2,5 s | Duração | +40% |
| Dízimo | 8 | Estouros por segundo | 4 |
| Voto × Letra × Glosa × conjunto sobre o mesmo dano | 2,5 vezes | Queimas na mesma pessoa | 2 |
| Atributo, cada um | 50 | Golpe cheio | +50% |
| Resistência a um elemento; geral; as duas | 50%; 20%; 60% | Pares de elemento | 1 igual e 1 misto |
| Mofo e Terra pesada, somados | 25% mais fraco | Saltos do raio | 3, só na Cheia |
| Calor fixo de nomes, velas e similares | +60 | Lacaios, corpos, inimigos | 7, 3, 8 |

"Lâmina presa" (2 vezes) fica fora do 2,5 e não soma com Vala funda: vale o maior. O tamanho dos lacaios do Abade também fica fora. Silêncio entra nos 35%; só o Linho repartido multiplica por 0,6 depois.

### 5.3 Contra a build obrigatória
1. Cada Voto dá e tira. 2. Cada um brilha numa cidade e sofre em outra. 3. Trocar é de graça. 4. Inimigo não fica imune a nada: a defesa pede outra resposta, nunca outra build.
5. Forte demais: baixar **o Voto**, de 5 em 5 pontos; nunca subir os inimigos. Fraca demais: primeiro aliviar um custo, depois subir número.

### 5.4 O piloto
`medir_jornada.py --build <id>`: gasta pontos na ordem da lista `pilotos` (seção 6.3), escolhe peça pelo número principal do Voto e **joga** do jeito dela:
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
| Uso | Parte do dano que vem do que o Voto muda | 30% ou mais |
| Espalhamento | Pior ÷ melhor build em tempo de vale | 1,25 ou menos |
| **Sem Voto, sem glosa, arma de osso** | Linha de base, antes e depois de cada fatia no mesmo dia | Calor perdido dentro de 3 pontos do que está em `combate.md`, 5 |

Linha de base fora disso na fatia 1: nós de número de 9 para 7%. Fatia 3: a base do vale, até o nível 9, tem de sair **igual**: atributo, joia e Cheio não existem lá, e peça até o nível 3 não traz a linha. Builds com glosa acima de 120% na fatia 2: baixar as faixas em 20%, sem mexer nas cidades.
**Meta do Inverno** (fatia 3): mediano no nível esperado, 0,5 a 1,5 morte por vale; 15 a 25 min; nenhuma etapa abaixo de 50%. Fora disso, mexer só na linha daquele nível.
Com 24 jornadas uma morte muda uns 4 pontos: diferença menor que isso é sorte.

## 6. Construção
### 6.1 Fatias
A **0** não aparece para o jogador. Da G1 em diante, cada uma se joga e se publica sozinha. **G** e **R** são a guerra viva e a Resistência (`resistencia.md`, 9); **E**, os eventos do mundo (`eventos.md`, 7). "Passo" = passo de `expansao.md`, 5.
| # | Entra | Passos | Joga-se | Pronto quando |
|---|---|---|---|---|
| **0** | A base: save 3 com migração, dono, habilidade por espaço, conta única em **sete grupos** (5.2), com os quatro atributos parados em 10, e o campo `elemento` em todo dano, sempre `osso`; tudo invisível | 1 a 4 | Igual a hoje | Os testes de hoje e os novos de lá passam; linha de base parada |
| **G1** | **A guerra viva:** tramas, guarda, cidade que cai e se reconquista; trégua e levas sem fim | | O vale contra-ataca desde a 1ª conquista | Critérios 1 a 9 de lá |
| **E1** | **A terra transborda:** o Transbordo, o Nevoeiro, os Lumes à janela; o Regente | | O mapa muda de cara, e ele pode provocar | `eventos.md`, 3 a 7 |
| **1** | A Página com 29 nós, casa única das Letras, Letras das 3 habilidades, Votos **Procissão, Pira e Mão Fria**, os elementos **Frio** e **Fogo** com estado, ícone e fraqueza, **armas de brasa e de geada**, raspar, save 4, piloto com `--build` | 5, e do 6 só o que ela usa | 3 builds e a de hoje, no vale | Critérios 1 a 6, 23 e 30 |
| **G2** | Quatro feitios de trama, carroça de ferro, tramas pequenas, prisioneiro | | Tramas diferentes umas das outras | Critério 10 de lá |
| **E2** | Nevão, Queimada, Nomes à flor da terra; dia e noite | | Neve e fogo no campo | `eventos.md`, 3 a 6 |
| **2** | Famílias de jeito, faixas, 6 extras, **dano de um elemento, pares de fogo e frio**, 11 glosas, **Rubricas de Frio e Fogo**, gelo que quebra e que derrete, Livro das Margens, tinta, inscrever, **juntar 3 em 1**, a 3ª Letra de Avançar, Estalar e Cortejo, comparação de 4 números | 6 | A build muda com o que cai | Critérios 7 a 10 e 16 |
| **R1** | Casa grande: acampamento em 4 localidades, a Fornada | | O fim do vale com chefe | Critérios 11 a 13 de lá |
| **E3** | Romaria dos lumes, Cheia, Sinos; 4 glosas de evento; **Raio**, a arma, a Rubrica e os pares dele, e Molhado; **Luz** | | A humanidade muda o mapa | `eventos.md`, 8 |
| **3** | Níveis 1 a 3 do Inverno, nível 30, Rol; **atributos (nas peças do nível 4 em diante, joias e cartões), Cheio, anéis e amuleto**, elementos deles contra ele, **resistência a fogo, luz e raio**, trovoada, cidade que se prepara, escolhas grandes dos níveis 10 a 30 | 7, para refazer o vale sem perder o herói | O jogo não acaba | Critérios 11, 12, 18 a 20, 28, 29, 31 e 32 |
| **E4** | Muro, Carro do Sino, Cadernos, peso das levas sem teto | | Chefe do mundo e temporada sem servidor | `eventos.md`, 9 e 10 |
| **R2** | O que fazer com quem perdeu; mudam-se; lugares ocupados | | Cada casa muda a seguinte | Critério 14 de lá |
| **4** | Sopro, Vala, Mortalha, escolher 3 de 6, Votos **Abade, Cova Rasa e Silêncio**, 7 glosas, a 3ª Letra das outras três: 48 nós; **selo e 5 conjuntos**; **Podridão**, a arma, a Rubrica e os pares dela, e fogo-fátuo | | 6 builds | Todas nas metas da 5.4; critérios 21 e 22 |
| **R3** | A Lapa: primeira dungeon e o motor de salas | 7, como porta | Descer a uma gruta | Critério 15 de lá |
| **5** | Vigílias, regras, segundo truque dos chefes, degraus | 7, como porta | Sessão de 4 min | Critérios 13 e 14 |
| **R4** | Serra de Casal de Cima; Pedreira e Ermida ocupadas. **R5**, as adegas, quando houver Venâncio leve e Guiomar | | Subir sob pedras | `resistencia.md`, 9 |
| **6, com R6** | A assembleia (R6), níveis 4 a 6 do Inverno, emendar, iluminar, passar a limpo, arca, Necrológio, 3 páginas guardadas (árvore, habilidades e peças) | | Progressão longa | Critérios 15 a 17 com tudo |

**Dentro da fatia 1, nesta ordem:** (a) save 4 e árvore equivalente aos treinos, e medir; (b) tela; (c) Letras; (d) Pira, com Fogo; (e) Procissão; (f) Mão Fria, com Frio; (g) as duas armas; (h) piloto e metas.
**Dentro da fatia 3:** (a) refazer o vale no Inverno e o nível 30; (b) atributos nas peças e nos cartões, com a linha de base do vale igual; (c) Cheio; (d) anéis e amuleto; (e) Emenda, Letra dobrada, Grau 4; (f) piloto. Se pesar, (d) e (e) saem numa publicação à parte.
**Se apertar, corte:** pares mistos de podridão, cidade que se prepara, Podridão nos lacaios, Grau 4, 2ª Letra dobrada, dois dos cinco conjuntos, Necrológio, Rol, arca, famílias novas, duas tramas ao mesmo tempo. **Não corte:** fatia 0, E1, Votos, livro que guarda glosa, raspar grátis, níveis 1 a 3 do Inverno, três páginas à escolha.

### 6.2 Animações e peso
Só ações que já existem, nos modelos que já existem. Mira, interrupção e recusa são as de hoje.
| O quê | Animação | Vale em | Desenhos a mais no pior quadro |
|---|---|---|---|
| Avançar, Estalar, Pira e Letras | `cast` ritmo 1,4 | 0,50 s | 0 (efeitos de hoje) |
| Sopro, Mortalha | `cast` ritmo 1,4 | 0,50 s | 1 cone; 1 anel |
| Cortejo, Vala | `summon` ritmo 1,6 | 0,79 s | Vala: 1 (disco e fendas numa malha, 600 triângulos) |
| Mão Fria, Terceira badalada | `attack` ritmo 1,25 | 0,27 s | 1: até 6 lâminas numa malha múltipla, 40 triângulos cada |
| Procissão, Osso que volta, Ossos teimosos | Lacaio: `spawn` | ao fim do `spawn` | 0: o corpo dá lugar ao lacaio |
| Cheio, Letras novas | As de hoje | igual | 0 a 1: brilho na mão, efeitos que já existem |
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
O Programador copia os blocos abaixo. Quem é de todas as classes fica fora de `classes/` e `arvores/`.
| Arquivo | O que tem | F |
|---|---|---|
| `classes/necromante.json` | O de `expansao.md`, 4 | 1 |
| `arvore.json` | Regras da Página, tela, tetos e nós comuns | 1 |
| `arvores/necromante.json` | Habilidades, Votos, a Página dele, ordem de compra dos pilotos | 1 e 4 |
| `pecas.json` | Famílias, extras, raridades, glosas, scriptorium | 2 e 6 |
| `atributos.json` | Atributos, limiares, cartões, principal da classe | 0 (parado), 3 |
| `joias.json` | Espaços, quedas, conjuntos | 3 e 4 |
| `elementos.json` | Elementos, estados, combinações, Rubricas, quem é fraco a quê | 0 (só `osso`), 1, 2, E3, 4 |
| `invernos.json` | Dificuldade, Rol, Necrológio | 3 e 6 |
| `vigilias.json` | Salas, regras, chefes | 5 |
| `eventos.json`, `cadernos.json` | Regente, levas, paletas, eventos; temporadas (`eventos.md`, 8) | E1 e E4 |

| Muda em `rpg.json` | Para | F |
|---|---|---|
| `treinos` | Sai; vale `arvore.json` | 1 |
| `habilidades` | `por_grau` fica; ganha `efeito` e `marcas` (`expansao.md`, 4). Vala, Sopro e Mortalha com nível e ritmo da seção 1.5 | 1 e 4 |
| `itens`, `bolsa` | `encaixes` e `extras` passam a `pecas.json`; `desfazer` fica e ganha tinta | 2 |
| `nivel.maximo_fatia_2` | 9 vale até `venceu`; depois 30 | 3 |
| `exercito.conta_no_nivel` | [4] vira [4, 12, 18, 24] | 3 |
| `itens.nivel_maximo_fatia_2` | Vale `nivel_da_peca` de `invernos.json` | 3 |

`arvore.json`:
```json
{
"_leia": "arvore = pontos percentuais por grau, somados entre si e multiplicados uma vez; soma = entra junto com nivel e pecas. entra_na = fatia do builds.md, 6.",
"regras": {"ponto_por_nivel": 1, "raspar_em": "marco", "raspar_custa": 0, "votos_por_vez": 1, "letras_por_habilidade": 1, "letra_dobrada_no_nivel": [20, 30], "emenda_do_voto": {"no_nivel": 15, "da_vezes": 1.25, "custa_vezes": 0.5}, "grau_4_no_nivel": 25},
"tela": {"no": 84, "coluna": 126, "linha": 96, "painel": 340},
"tetos": {"reducao_dano_pct": 35, "recarga_pct": 40, "recarga_minima_s": 2.5, "area_pct": 40, "duracao_pct": 40, "dizimo_calor": 8, "voto_letra_glosa_vezes": 2.5, "estouros_por_s": 4, "calor_fixo": 60},
"nos_comuns": {
  "cinza_fina": {"nome": "Cinza fina", "graus": 2, "entra_na": 1, "arvore": {"habilidade_pct": 9}, "no_ultimo": {"quando": "habilidade_valeu", "se": {"pegou": 3}, "faz": [{"recarga": {"de": "ela", "volta_pct": 10}}]}, "texto": "+9% de dano das habilidades e queimas"},
  "brasa_guardada": {"nome": "Brasa guardada", "graus": 2, "entra_na": 1, "soma": {"calor_maximo": 9}, "no_ultimo": {"quando": "sempre", "faz": [{"muda": {"campo": "brasa_maxima", "valor": 20}}]}, "texto": "+9 de calor máximo"},
  "mao_aberta": {"nome": "Mão aberta", "graus": 2, "entra_na": 1, "soma": {"area_pct": 8}, "texto": "+8% de alcance em estouro, vala, queima e sopro"},
  "mao_pesada": {"nome": "Mão pesada", "graus": 2, "entra_na": 1, "arvore": {"dano_pct": 9}, "no_ultimo": {"quando": "inimigo_caiu", "se": {"com": "golpe"}, "faz": [{"muda": {"campo": "proximo_golpe_ritmo", "pct": 30}}]}, "texto": "+9% de dano dele"},
  "pano_grosso": {"nome": "Pano grosso", "graus": 2, "entra_na": 1, "soma": {"reducao_dano_pct": 3}, "no_ultimo": {"quando": "sempre", "faz": [{"muda": {"campo": "tropeca_no_primeiro", "valor": false}}]}, "texto": "3% menos dano recebido"},
  "mao_certa": {"nome": "Mão certa", "graus": 2, "entra_na": 1, "em_presos_pct": 12, "texto": "+12% de dano em quem está preso, lento ou de lâmina presa"},
  "passo_leve": {"nome": "Passo leve", "graus": 2, "entra_na": 1, "soma": {"recarga_pct": 5}, "texto": "5% menos recarga"},
  "vigilia_longa": {"nome": "Vigília longa", "graus": 3, "entra_na": 1, "por_queda_dele": {"dano_pct": 2}, "por_s": 6.0, "pilha": 5, "texto": "Cada queda feita por ele: +2% de dano por 6 s, até 5 vezes"},
  "ultimo_calor": {"nome": "Último calor", "graus": 2, "entra_na": 1, "abaixo_de_pct": 35, "reducao_dano_pct": 9, "texto": "Com menos de 35% do calor, 9% menos dano recebido"}
}
}
```

`arvores/necromante.json` (nó com `comum` busca o resto em `nos_comuns`; Letras com o mesmo `letra_de` se excluem e são uma casa na tela; `no_ultimo` vale no 2º grau; `pede` = grau mínimo de outro nó; `gastos` = pontos já postos):
```json
{
"classe": "necromante",
"habilidades": {"gratis_no_nivel": {"avancar": 2, "estalar": 3, "cortejo": 5}, "aprende_no_nivel": {"sopro": 3, "vala": 4, "mortalha": 6}, "espacos": 3},
"ramos": {"ossos": "Ossos", "cinza": "Cinza", "frio": "Frio"},
"votos": {
  "voto_procissao": {"ergue_a_cada_s": 4.0, "raio": 8.0, "custo_vezes": 0.5, "lacaio_dano_vezes": 1.15, "dizimo_calor": 1, "golpe_vezes": 0.65, "colher": false, "numero": "exercito"},
  "voto_abade": {"contas": 3, "vezes": 1.5, "vezes_por_conta_a_mais": 0.2, "alvos": 3, "vale_no_dobre": 2, "escala": 1.12, "numero": "exercito"},
  "voto_pira": {"corpo_a_ate_m": 8.0, "recarga_s": 3.0, "calor": 6, "lacaio_dano_vezes": 0.7, "linha_nao_reabre_s": 8.0, "numero": "poder"},
  "voto_cova_rasa": {"raio": 2.5, "dano_por_s": 2.5, "a_cada_s": 0.5, "queimas_por_pessoa": 2, "corpo_dura_mais_s": 6.0, "erguer_custo_vezes": 2.0, "numero": "poder"},
  "voto_mao_fria": {"alcance": 6.0, "largura": 0.8, "velocidade": 14.0, "atravessa": 3, "dano_vezes": 0.75, "calor_se_acerta": 2, "normal_com_calor_ate": 10, "linha_fechada": {"atravessa": 1, "dano_vezes": 0.25}, "lacaio_dano_vezes": 0.9, "numero": "golpe"},
  "voto_silencio": {"por_nome": {"dano_pct": 4, "reducao_dano_pct": 4}, "calor_por_queda_dele": 2, "tropeco_apaga": 1, "trabalha_a_m": 8.0, "atacantes": 4, "sai_ritmo": 2.0, "numero": "golpe"}
},
"nos": {
  "ossos_fortes": {"nome": "Ossos fortes", "graus": 2, "entra_na": 1, "arvore": {"lacaio_vida_pct": 9}, "no_ultimo": {"quando": "ergueu", "faz": [{"muda": {"campo": "lacaio_reducao", "pct": 50, "por_s": 3.0}}]}, "texto": "+9% de vida dos lacaios", "ramo": "ossos", "col": 1, "faixa": "a", "pede": {}, "gastos": 0},
  "fio_novo": {"nome": "Fio novo", "graus": 2, "entra_na": 1, "arvore": {"lacaio_dano_pct": 9}, "no_ultimo": {"quando": "inimigo_caiu", "se": {"com": "lacaio"}, "faz": [{"muda": {"campo": "pausa_do_lacaio_s", "valor": 0}}]}, "texto": "+9% de dano dos lacaios", "ramo": "ossos", "col": 1, "faixa": "b", "pede": {}, "gastos": 0},
  "avancar": {"nome": "Toque de avançar", "graus": 3, "entra_na": 1, "habilidade": "avancar", "texto": "Habilidade; grau 1 de graça no nível 2", "ramo": "ossos", "col": 2, "faixa": "a", "pede": {}, "gastos": 0},
  "passo_junto": {"nome": "Passo junto", "graus": 3, "entra_na": 1, "perto_m": 4.0, "lacaio_reducao_pct": 8, "texto": "Lacaio a até 4 m dele leva 8% menos dano", "ramo": "ossos", "col": 2, "faixa": "b", "pede": {"ossos_fortes": 1}, "gastos": 0},
  "cerco": {"nome": "Letra: Cerco", "graus": 1, "entra_na": 1, "letra_de": "avancar", "provoca_raio_m": 4.0, "provoca_s": 3.0, "dano_pct_vezes": 0.5, "texto": "Quem está a 4 m do ponto só ataca lacaio por 3 s; o bônus de dano da ordem cai à metade", "ramo": "ossos", "col": 3, "faixa": "a", "pede": {"avancar": 1}, "gastos": 2},
  "carga": {"nome": "Letra: Carga", "graus": 1, "entra_na": 1, "letra_de": "avancar", "primeiro_golpe_vezes": 2.0, "tropeca": true, "dura_vezes": 0.6, "texto": "O 1º golpe de cada lacaio vale 2 vezes e faz tropeçar; a ordem dura 40% menos", "ramo": "ossos", "col": 3, "faixa": "b", "pede": {"avancar": 1}, "gastos": 2},
  "roda": {"nome": "Letra: Roda", "graus": 1, "entra_na": 2, "letra_de": "avancar", "volta": true, "dura_s": 3.0, "lacaio_reducao_pct": 50, "lento_no_raio": 3.0, "texto": "Os lacaios voltam e o cercam por 3 s, com metade do dano recebido; quem entra na roda fica lento", "ramo": "ossos", "col": 3, "faixa": "c", "pede": {"avancar": 1}, "gastos": 2},
  "voto_procissao": {"nome": "Voto da Procissão", "graus": 1, "entra_na": 1, "voto": true, "ramo": "ossos", "col": 4, "faixa": "a", "pede": {"fio_novo": 1}, "gastos": 3},
  "voto_abade": {"nome": "Voto do Abade", "graus": 1, "entra_na": 4, "voto": true, "ramo": "ossos", "col": 4, "faixa": "b", "pede": {"ossos_fortes": 1}, "gastos": 3},
  "cortejo": {"nome": "Cortejo", "graus": 3, "entra_na": 1, "habilidade": "cortejo", "texto": "Habilidade; grau 1 de graça no nível 5", "ramo": "ossos", "col": 5, "faixa": "a", "pede": {}, "gastos": 0},
  "dizimo_maior": {"nome": "Dízimo maior", "graus": 3, "entra_na": 1, "soma": {"dizimo_calor": 1}, "texto": "+1 de calor por queda feita por lacaio", "ramo": "ossos", "col": 5, "faixa": "b", "pede": {"fio_novo": 1}, "gastos": 4},
  "cortejo_curto": {"nome": "Letra: Cortejo curto", "graus": 1, "entra_na": 1, "letra_de": "cortejo", "recarga_vezes": 0.55, "corpos_maximos": 2, "texto": "Recarga 30 vira 16,5 s, mas ergue no máximo 2", "ramo": "ossos", "col": 6, "faixa": "a", "pede": {"cortejo": 1}, "gastos": 6},
  "cortejo_de_guerra": {"nome": "Letra: Cortejo de guerra", "graus": 1, "entra_na": 1, "letra_de": "cortejo", "lacaio_dano_pct": 40, "por_s": 8.0, "calor_mais": 10, "texto": "Todo o exército bate 40% mais por 8 s; custa mais 10 de calor", "ramo": "ossos", "col": 6, "faixa": "b", "pede": {"cortejo": 1}, "gastos": 6},
  "despedida": {"nome": "Letra: Despedida", "graus": 1, "entra_na": 2, "letra_de": "cortejo", "no_fim_estoura": {"dano_parte": 0.6}, "texto": "Os que passam do teto correm e estouram no fim do tempo", "ramo": "ossos", "col": 6, "faixa": "c", "pede": {"cortejo": 1}, "gastos": 6},
  "livro_cheio": {"nome": "Livro cheio", "graus": 3, "entra_na": 1, "por_lacaio": {"dano_pct": 1.5}, "texto": "Cada lacaio de pé dá a ele +1,5% de dano", "ramo": "ossos", "col": 7, "faixa": "a", "pede": {"cortejo": 1}, "gastos": 9},
  "ossos_teimosos": {"nome": "Ossos teimosos", "graus": 3, "entra_na": 1, "a_cada_s": [14.0, 11.0, 8.0], "volta_vida_pct": 40, "volta_s": 2.0, "texto": "A cada 14, 11 ou 8 s, o lacaio que cai volta em 2 s com 40% da vida", "ramo": "ossos", "col": 7, "faixa": "b", "pede": {"dizimo_maior": 1}, "gastos": 9},
  "cinza_fina": {"comum": true, "ramo": "cinza", "col": 1, "faixa": "a", "pede": {}, "gastos": 0},
  "brasa_guardada": {"comum": true, "ramo": "cinza", "col": 1, "faixa": "b", "pede": {}, "gastos": 0},
  "estalar": {"nome": "Estalar ossos", "graus": 3, "entra_na": 1, "habilidade": "estalar", "texto": "Habilidade; grau 1 de graça no nível 3", "ramo": "cinza", "col": 2, "faixa": "a", "pede": {}, "gastos": 0},
  "osso_limpo": {"nome": "Osso limpo", "graus": 3, "entra_na": 1, "soma": {"calor_colhido_pct": 10}, "corpo_dura_mais_s": 2.0, "texto": "Colher rende 10% mais; o corpo dura 2 s a mais", "ramo": "cinza", "col": 2, "faixa": "b", "pede": {"brasa_guardada": 1}, "gastos": 0},
  "estouro_largo": {"nome": "Letra: Estouro largo", "graus": 1, "entra_na": 1, "letra_de": "estalar", "raio_vezes": 1.4, "dano_vezes": 0.75, "texto": "Raio 40% maior, dano 25% menor", "ramo": "cinza", "col": 3, "faixa": "a", "pede": {"estalar": 1}, "gastos": 2},
  "estouro_seco": {"nome": "Letra: Estouro seco", "graus": 1, "entra_na": 1, "letra_de": "estalar", "raio_vezes": 0.7, "dano_vezes": 1.6, "texto": "Raio 30% menor, dano 60% maior", "ramo": "cinza", "col": 3, "faixa": "b", "pede": {"estalar": 1}, "gastos": 2},
  "estouro_que_prende": {"nome": "Letra: Estouro que prende", "graus": 1, "entra_na": 2, "letra_de": "estalar", "dano_vezes": 0.5, "prende_s": 1.5, "texto": "Metade do dano, e prende por 1,5 s", "ramo": "cinza", "col": 3, "faixa": "c", "pede": {"estalar": 1}, "gastos": 2},
  "voto_pira": {"nome": "Voto da Pira", "graus": 1, "entra_na": 1, "voto": true, "ramo": "cinza", "col": 4, "faixa": "a", "pede": {"cinza_fina": 1}, "gastos": 3},
  "voto_cova_rasa": {"nome": "Voto da Cova Rasa", "graus": 1, "entra_na": 4, "voto": true, "ramo": "cinza", "col": 4, "faixa": "b", "pede": {"cinza_fina": 1}, "gastos": 3},
  "vala": {"nome": "Vala aberta", "graus": 3, "entra_na": 4, "habilidade": "vala", "texto": "Habilidade; aprende-se com 1 ponto a partir do nível 4", "ramo": "cinza", "col": 5, "faixa": "a", "pede": {}, "gastos": 0},
  "terra_pesada": {"nome": "Terra pesada", "graus": 3, "entra_na": 4, "dano_menos_pct": 5, "texto": "Quem queima, está preso ou lento bate 5% mais fraco", "ramo": "cinza", "col": 5, "faixa": "b", "pede": {"cinza_fina": 1}, "gastos": 4},
  "vala_larga": {"nome": "Letra: Vala larga", "graus": 1, "entra_na": 4, "letra_de": "vala", "raio_vezes": 1.4, "prende_vezes": 0.7, "texto": "Raio 40% maior, prende 30% menos tempo", "ramo": "cinza", "col": 6, "faixa": "a", "pede": {"vala": 1}, "gastos": 6},
  "vala_funda": {"nome": "Letra: Vala funda", "graus": 1, "entra_na": 4, "letra_de": "vala", "descoberto_vezes": 1.5, "texto": "Quem está preso leva 50% mais dano (não soma com lâmina presa: vale o maior)", "ramo": "cinza", "col": 6, "faixa": "b", "pede": {"vala": 1}, "gastos": 6},
  "vala_que_segue": {"nome": "Letra: Vala que segue", "graus": 1, "entra_na": 4, "letra_de": "vala", "segue": true, "prende_vezes": 0.0, "lento": true, "texto": "Abre-se debaixo dele e anda com ele; deixa lento em vez de prender", "ramo": "cinza", "col": 6, "faixa": "c", "pede": {"vala": 1}, "gastos": 6},
  "cova_que_paga": {"nome": "Cova que paga", "graus": 3, "entra_na": 1, "calor_por_corpo": 1, "texto": "Todo corpo gasto, de qualquer jeito, devolve 1 de calor", "ramo": "cinza", "col": 7, "faixa": "a", "pede": {"osso_limpo": 1}, "gastos": 9},
  "mao_aberta": {"comum": true, "ramo": "cinza", "col": 7, "faixa": "b", "pede": {"cinza_fina": 1}, "gastos": 9},
  "mao_pesada": {"comum": true, "ramo": "frio", "col": 1, "faixa": "a", "pede": {}, "gastos": 0},
  "pano_grosso": {"comum": true, "ramo": "frio", "col": 1, "faixa": "b", "pede": {}, "gastos": 0},
  "sopro": {"nome": "Sopro frio", "graus": 3, "entra_na": 4, "habilidade": "sopro", "texto": "Habilidade; aprende-se com 1 ponto a partir do nível 3", "ramo": "frio", "col": 2, "faixa": "a", "pede": {}, "gastos": 0},
  "mao_certa": {"comum": true, "ramo": "frio", "col": 2, "faixa": "b", "pede": {"mao_pesada": 1}, "gastos": 0},
  "geada": {"nome": "Letra: Geada", "graus": 1, "entra_na": 4, "letra_de": "sopro", "prende_s": 1.2, "lentidao_vezes": 0.0, "texto": "Prende por 1,2 s em vez de deixar lento", "ramo": "frio", "col": 3, "faixa": "a", "pede": {"sopro": 1}, "gastos": 2},
  "sopro_longo": {"nome": "Letra: Sopro longo", "graus": 1, "entra_na": 4, "letra_de": "sopro", "alcance": 8.0, "cone": 0.9, "dano_vezes": 1.3, "texto": "Vira faixa de 8 m, com 30% mais dano", "ramo": "frio", "col": 3, "faixa": "b", "pede": {"sopro": 1}, "gastos": 2},
  "sopro_que_colhe": {"nome": "Letra: Sopro que colhe", "graus": 1, "entra_na": 4, "letra_de": "sopro", "colhe_parte": 0.6, "fecha_com": ["voto_procissao"], "texto": "Colhe os corpos do cone, cada um por 60% do calor", "ramo": "frio", "col": 3, "faixa": "c", "pede": {"sopro": 1}, "gastos": 2},
  "voto_mao_fria": {"nome": "Voto da Mão Fria", "graus": 1, "entra_na": 1, "voto": true, "ramo": "frio", "col": 4, "faixa": "a", "pede": {"mao_pesada": 1}, "gastos": 3},
  "voto_silencio": {"nome": "Voto do Silêncio", "graus": 1, "entra_na": 4, "voto": true, "ramo": "frio", "col": 4, "faixa": "b", "pede": {"pano_grosso": 1}, "gastos": 3},
  "mortalha": {"nome": "Mortalha", "graus": 3, "entra_na": 4, "habilidade": "mortalha", "texto": "Habilidade; aprende-se com 1 ponto a partir do nível 6", "ramo": "frio", "col": 5, "faixa": "a", "pede": {}, "gastos": 0},
  "passo_leve": {"comum": true, "ramo": "frio", "col": 5, "faixa": "b", "pede": {"mao_pesada": 1}, "gastos": 4},
  "linho_repartido": {"nome": "Letra: Linho repartido", "graus": 1, "entra_na": 4, "letra_de": "mortalha", "todos_reducao_pct": 40, "nao_passa": true, "texto": "Ele e os lacaios levam 40% menos; nada passa para o lacaio", "ramo": "frio", "col": 6, "faixa": "a", "pede": {"mortalha": 1}, "gastos": 6},
  "linho_curto": {"nome": "Letra: Linho curto", "graus": 1, "entra_na": 4, "letra_de": "mortalha", "recarga_vezes": 0.6, "dura_vezes": 0.5, "texto": "Recarga 40% menor, dura metade", "ramo": "frio", "col": 6, "faixa": "b", "pede": {"mortalha": 1}, "gastos": 6},
  "linho_que_gela": {"nome": "Letra: Linho que gela", "graus": 1, "entra_na": 4, "letra_de": "mortalha", "quem_bate_fica_lento_s": 2.0, "texto": "Quem bate nele fica lento por 2 s", "ramo": "frio", "col": 6, "faixa": "c", "pede": {"mortalha": 1}, "gastos": 6},
  "vigilia_longa": {"comum": true, "ramo": "frio", "col": 7, "faixa": "a", "pede": {"mao_certa": 1}, "gastos": 9},
  "ultimo_calor": {"comum": true, "ramo": "frio", "col": 7, "faixa": "b", "pede": {"pano_grosso": 1}, "gastos": 9}
},
"pilotos": {
  "procissao": ["fio_novo", "fio_novo", "carga", "voto_procissao", "ossos_fortes", "dizimo_maior", "cortejo", "cortejo_de_guerra", "passo_junto", "passo_junto", "passo_junto", "avancar", "avancar", "dizimo_maior", "dizimo_maior", "cortejo", "ossos_teimosos", "ossos_teimosos", "ossos_teimosos", "livro_cheio", "livro_cheio", "livro_cheio", "ossos_fortes", "brasa_guardada", "brasa_guardada", "osso_limpo", "osso_limpo", "osso_limpo", "pano_grosso"],
  "abade": ["ossos_fortes", "ossos_fortes", "cerco", "voto_abade", "passo_junto", "passo_junto", "avancar", "passo_junto", "avancar", "fio_novo", "fio_novo", "mortalha", "linho_repartido", "mortalha", "mortalha", "pano_grosso", "pano_grosso", "ultimo_calor", "ultimo_calor", "dizimo_maior", "ossos_teimosos", "ossos_teimosos", "ossos_teimosos", "sopro", "geada", "sopro", "sopro", "brasa_guardada", "brasa_guardada"],
  "pira": ["cinza_fina", "cinza_fina", "estouro_largo", "voto_pira", "estalar", "brasa_guardada", "osso_limpo", "cortejo_curto", "brasa_guardada", "osso_limpo", "osso_limpo", "estalar", "cova_que_paga", "cova_que_paga", "cova_que_paga", "mao_aberta", "mao_aberta", "mao_pesada", "passo_leve", "passo_leve", "cortejo", "cortejo", "vala", "vala_larga", "vala", "vala", "mao_pesada", "pano_grosso", "pano_grosso"],
  "cova_rasa": ["cinza_fina", "cinza_fina", "vala", "voto_cova_rasa", "brasa_guardada", "terra_pesada", "vala_larga", "terra_pesada", "vala", "vala", "terra_pesada", "brasa_guardada", "mao_aberta", "mao_aberta", "sopro", "geada", "sopro", "sopro", "mao_pesada", "passo_leve", "passo_leve", "estouro_que_prende", "estalar", "estalar", "osso_limpo", "osso_limpo", "osso_limpo", "pano_grosso", "pano_grosso"],
  "mao_fria": ["mao_pesada", "mao_pesada", "cerco", "voto_mao_fria", "mao_certa", "passo_leve", "mao_certa", "passo_leve", "sopro", "sopro_longo", "sopro", "sopro", "vigilia_longa", "vigilia_longa", "vigilia_longa", "ossos_fortes", "ossos_fortes", "passo_junto", "passo_junto", "passo_junto", "avancar", "avancar", "pano_grosso", "pano_grosso", "ultimo_calor", "ultimo_calor", "fio_novo", "fio_novo", "brasa_guardada"],
  "silencio": ["pano_grosso", "mao_pesada", "sopro", "voto_silencio", "geada", "mao_pesada", "mao_certa", "pano_grosso", "mao_certa", "sopro", "sopro", "vigilia_longa", "vigilia_longa", "vigilia_longa", "ultimo_calor", "ultimo_calor", "mortalha", "linho_que_gela", "mortalha", "mortalha", "brasa_guardada", "brasa_guardada", "vala", "vala_que_segue", "vala", "vala", "osso_limpo", "osso_limpo", "osso_limpo"]
}
}
```
Na linha fechada, o 0,25 da Mão Fria **substitui** `coberto_vezes`; o 0,75 do Voto ainda entra. `pilotos` é a compra em ordem: o que passar dos pontos, ou for de fatia futura, espera.

`pecas.json` (nas glosas, `[a, b]` é a faixa do pior ao melhor sorteio):
```json
{
  "_leia": "familias: linha fixa por nivel, vezes a sorte da peca. extras: faixa * (0.6 + 0.2 * nivel). classe: todas ou o id de uma. Os extras sem limite de encaixe saem tambem nas joias, menos os de sai_em com anel ou amuleto, que so saem onde diz. jeito: pct por nivel. vai_em: gume ou pano.",
  "sorte_da_linha_fixa": [0.9, 1.1],
  "familias": {"necromante": {
    "arma": {"baculo": {"dano_pct": 12}, "vara_de_cinza": {"habilidade_pct": 12}},
    "cabeca": {"capuz": {"lacaio_dano_pct": 6}, "coifa": {"jeito": "golpe_depois_de_habilidade", "pct": 10}},
    "peito": {"habito": {"calor_maximo": 10}, "cilicio": {"jeito": "lacaios_respondem", "pct": 5, "raio_m": 5.0, "por_s": 3.0}},
    "bracos": {"bracais": {"lacaio_vida_pct": 6}, "mangas": {"jeito": "gesto_mais_rapido", "pct": 5, "em": ["erguer", "colher"]}},
    "pernas": {"grevas": {"reducao_dano_pct": 2}, "barra_pesada": {"jeito": "pe_firme", "pct": 8}},
    "pes": {"botas": {"recarga_pct": 3}, "sandalias": {"jeito": "passo_depois_de_habilidade", "pct": 4, "por_s": 2.0}}
  }},
  "extras": {
    "dano_pct": {"classe": "todas", "faixa": [4, 8], "sai_em": ["arma", "cabeca", "bracos"]},
    "calor_maximo": {"classe": "todas", "faixa": [6, 10], "sai_em": ["peito", "pernas"]},
    "recarga_pct": {"classe": "todas", "faixa": [3, 6], "sai_em": ["pes", "pernas"]},
    "xp_pct": {"classe": "todas", "faixa": [4, 8], "sai_em": ["pes"]},
    "lacaio_dano_pct": {"classe": "necromante", "faixa": [4, 8], "sai_em": ["arma", "cabeca", "bracos"]},
    "lacaio_vida_pct": {"classe": "necromante", "faixa": [5, 10], "sai_em": ["peito", "pernas", "bracos"]},
    "dizimo_calor": {"classe": "necromante", "faixa": [1, 2], "sai_em": ["cabeca", "peito"]},
    "calor_colhido_pct": {"classe": "necromante", "faixa": [8, 15], "sai_em": ["peito", "pernas"]},
    "habilidade_pct": {"classe": "todas", "faixa": [4, 8], "sai_em": ["arma", "cabeca", "bracos"]},
    "area_pct": {"classe": "todas", "faixa": [3, 5], "sai_em": ["arma", "bracos"]},
    "em_presos_pct": {"classe": "todas", "faixa": [5, 9], "sai_em": ["arma", "bracos", "pes"]},
    "calor_por_queda_dele": {"classe": "todas", "sai_em": ["cabeca", "peito"], "por_nivel": [[1, 1], [1, 1], [1, 1], [1, 2], [1, 2], [1, 2]]},
    "duracao_pct": {"classe": "todas", "faixa": [4, 7], "sai_em": ["cabeca", "pes"]},
    "reducao_dano_pct": {"classe": "todas", "faixa": [1, 2], "sai_em": ["peito", "pernas"]},
    "dano_de_elemento_pct": {"classe": "todas", "faixa": [6, 11], "sai_em": ["arma", "cabeca", "bracos", "anel"], "um_de": ["fogo", "frio", "raio", "podridao"], "de_um_que_usa": 0.5},
    "resiste_a_pct": {"classe": "todas", "faixa": [6, 10], "sai_em": ["peito", "pernas", "pes", "anel"], "um_de": ["fogo", "luz", "raio"]},
    "resiste_a_todos_pct": {"classe": "todas", "faixa": [2, 4], "sai_em": ["anel", "amuleto"]}
  },
  "arma_de_elemento": {"chance": 0.33, "um_de": ["fogo", "frio", "raio", "podridao"], "nome": {"fogo": "de brasa", "frio": "de geada", "raio": "de trovoada", "podridao": "de cova"}, "oferta": {"em": "primeira_cidade", "entre": ["fogo", "frio"], "raridade": "marcado"}},
  "raridades": {"glosa_em": ["lavrado", "reliquia"], "sorte_minima_da_reliquia": 0.5, "tinta": {"simples": 1, "marcado": 2, "lavrado": 5, "reliquia": 12}},
  "vai_em": {"gume": ["arma", "cabeca", "bracos"], "pano": ["peito", "pernas", "pes"]},
  "glosas": {
    "estouro_em_cadeia": {"classe": "necromante", "vai_em": "gume", "entra_na": 2, "muda": "estalar", "quando": "inimigo_caiu", "se": {"com": "estalar"}, "faz": [{"estouro": {"dano_parte": [0.4, 0.6], "raio": 2.0}}], "limite": {"saltos": 1}},
    "osso_que_volta": {"classe": "necromante", "vai_em": "pano", "entra_na": 2, "muda": "estalar", "quando": "habilidade_valeu", "se": {"habilidade": "estalar"}, "faz": [{"erguer": {"quem": "o_estalado", "em_s": [5.0, 3.0]}}], "limite": {"a_cada_s": 10.0}},
    "brasa_funda": {"classe": "necromante", "vai_em": "gume", "entra_na": 4, "muda": "estalar", "quando": "habilidade_valeu", "se": {"habilidade": "estalar"}, "faz": [{"queima": {"dano_por_s": [2.0, 3.5], "por_s": 4.0, "raio": "o_do_estouro"}}]},
    "lamina_larga": {"classe": "necromante", "vai_em": "gume", "entra_na": 2, "muda": "avancar", "quando": "sempre", "se": {"durante": "avancar"}, "faz": [{"alvos_mais": {"de": "lacaio", "quantos": 1, "dano_parte": [0.5, 0.7]}}]},
    "ordem_que_rende": {"classe": "necromante", "vai_em": "pano", "entra_na": 2, "muda": "avancar", "quando": "inimigo_caiu", "se": {"durante": "avancar", "n_seguidos": 3}, "faz": [{"recarga": {"de": "avancar", "volta_pct": [40, 60]}}], "limite": {"vezes": 1}},
    "a_frente_deles": {"classe": "necromante", "vai_em": "gume", "entra_na": 2, "muda": "avancar", "quando": "sempre", "se": {"durante": "avancar"}, "faz": [{"muda": {"campo": "dano", "pct": [20, 35]}}, {"muda": {"campo": "velocidade", "pct": 15}}]},
    "fila_sem_fim": {"classe": "necromante", "vai_em": "pano", "entra_na": 2, "muda": "cortejo", "quando": "inimigo_caiu", "faz": [{"recarga": {"de": "cortejo", "menos_s": [0.8, 1.3]}}]},
    "primeiro_da_fila": {"classe": "necromante", "vai_em": "gume", "entra_na": 4, "muda": "cortejo", "quando": "ergueu", "se": {"com": "cortejo"}, "faz": [{"muda": {"campo": "elite", "valor": true, "por_s": [12.0, 18.0]}}], "limite": {"vezes": 1}},
    "terceira_badalada": {"classe": "todas", "vai_em": "gume", "entra_na": 2, "muda": "golpe", "quando": "golpe_saiu", "se": {"n_seguidos": 3, "entre_eles_s": 2.0}, "faz": [{"gira": {"dano_vezes": [1.5, 1.9], "leque_da_lamina_graus": 50}}]},
    "mao_que_marca": {"classe": "necromante", "vai_em": "gume", "entra_na": 2, "muda": "golpe", "quando": "golpe_acertou", "faz": [{"marca": {"leva_mais_de": "lacaio", "pct": [25, 40], "por_s": 4.0}}]},
    "ferro_preso": {"classe": "todas", "vai_em": "pano", "entra_na": 2, "muda": "golpe", "quando": "golpe_acertou", "se": {"alvo": ["preso", "lamina_presa"]}, "faz": [{"calor": {"ganha": [2, 4]}}], "limite": {"a_cada_s": 1.0}},
    "vento_de_volta": {"classe": "necromante", "vai_em": "pano", "entra_na": 4, "muda": "sopro", "quando": "habilidade_valeu", "se": {"habilidade": "sopro"}, "faz": [{"puxa": {"m": [2.0, 3.0], "no_lugar_de": "lento"}}]},
    "geada_que_passa": {"classe": "necromante", "vai_em": "gume", "entra_na": 4, "muda": "sopro", "quando": "inimigo_caiu", "se": {"alvo": ["preso", "lento"]}, "faz": [{"lento": {"raio": [2.0, 3.0], "por_s": 2.0, "pct": "o_do_sopro"}}], "limite": {"saltos": 1}},
    "vala_faminta": {"classe": "necromante", "vai_em": "gume", "entra_na": 4, "muda": "vala", "quando": "inimigo_caiu", "se": {"com": "dentro_da_vala"}, "faz": [{"prolonga": {"de": "vala", "mais_s": [0.4, 0.8], "maximo_s": 3.0}}]},
    "linho_pesado": {"classe": "necromante", "vai_em": "gume", "entra_na": 4, "muda": "mortalha", "quando": "habilidade_acabou", "se": {"habilidade": "mortalha"}, "faz": [{"estouro": {"do_desviado_parte": [0.4, 0.6], "raio": 3.0, "teto_golpes": 4}}]},
    "dois_de_uma_vez": {"classe": "necromante", "vai_em": "pano", "entra_na": 2, "muda": "erguer", "quando": "ergueu", "se": {"com": "gesto"}, "faz": [{"erguer": {"quem": "corpo_mais_perto", "raio": 3.0, "vida_parte": [0.5, 0.8], "calor": 0}}], "limite": {"saltos": 1}},
    "colheita_larga": {"classe": "necromante", "vai_em": "pano", "entra_na": 2, "muda": "colher", "quando": "colheu", "faz": [{"calor": {"colhe_em_volta": 5.0, "rende_parte": [0.6, 0.9]}}], "limite": {"saltos": 1}},
    "ultima_vela": {"classe": "necromante", "vai_em": "pano", "entra_na": 4, "muda": "morte", "quando": "morreria", "se": {"minimo_lacaios": 2}, "faz": [{"salva": {"calor": 1, "sem_dano_s": 2.0, "exercito_parte": 0.5}}], "limite": {"a_cada_s": [150.0, 110.0]}}
  },
  "glosa_da_conquista": {"escolhe_1_de": 3, "primeira_oferta": {"necromante": ["estouro_em_cadeia", "mao_que_marca", "dois_de_uma_vez"]}, "so_na_primeira_vez": true},
  "scriptorium": {"inscrever_por_nivel": 8, "emendar_por_nivel": 4, "emendar_sobe_pct": 50, "emendar_teto_vezes": 4, "iluminar_por_nivel": [6, 12, 20, 30], "iluminar_pct": 5, "passar_a_limpo_por_nivel": 25, "juntar": {"quantas": 3, "tinta_por_nivel": {"simples": 1, "marcado": 3, "lavrado": 20, "reliquia": 20}}, "arca": 24}
}
```

`atributos.json` e `joias.json` (as joias usam `extras` e `raridades` de `pecas.json`):
```json
{
  "atributos": {
    "_leia": "ponto = por cento por ponto acima de comeca_em. limiar = [valor, regra]. Fatia 0: todos em comeca_em, e a conta sai igual a de hoje.",
    "comeca_em": 10, "teto": 50, "cartao": {"nos_niveis": [10, 15, 20, 25, 30], "soma": 3}, "voto_soma": 3, "voto_desde_nivel": 10, "cheio_pct": 50, "principal_pct": 0.15,
    "lista": {
      "punho": {"numero": "golpe", "ponto": {"dano": 0.6}, "limiar": [[25, {"cheio": {"de": "golpe", "a_cada_acertos": 8}}], [40, {"cheio": {"de": "golpe", "a_cada_acertos": 5}}]]},
      "saber": {"numero": "poder", "ponto": {"habilidade": 0.6}, "limiar": [[25, {"cheio": {"de": "habilidade", "a_cada": 4}}], [40, {"cheio": {"de": "habilidade", "a_cada": 3}}]]},
      "voz": {"numero": "exercito", "ponto": {"lacaio_dano": 0.4, "lacaio_vida": 0.4}, "limiar": [[25, {"cheio": {"de": "lacaio", "primeiros": 1}}], [40, {"cheio": {"de": "lacaio", "primeiros": 2}}]]},
      "folego": {"numero": "aguenta", "ponto": {"calor_maximo": 0.6}, "limiar": [[25, {"primeiro_golpe_vezes": 0.5, "a_cada_s": 20.0}], [40, {"primeiro_golpe_vezes": 0.5, "a_cada_s": 12.0}]]}
    },
    "nas_pecas": {
      "desde_nivel_da_peca": 4, "desde_nivel_do_heroi": 10, "faixa": {"4": [2, 2], "5": [2, 3], "6": [3, 4]}, "passar_a_limpo_soma": 1, "emendar_troca_sem_sorteio": true, "ilumina": false,
      "encaixes": {"arma": ["punho", "saber"], "cabeca": ["saber", "voz"], "peito": ["voz", "folego"], "bracos": ["punho", "voz"], "pernas": ["folego", "punho"], "pes": ["saber", "folego"]}
    },
    "principal": {"necromante": "saber"},
    "do_voto": {"voto_procissao": "voz", "voto_abade": "voz", "voto_pira": "saber", "voto_cova_rasa": "saber", "voto_mao_fria": "punho", "voto_silencio": "punho"}
  },
  "joias": {
    "espacos": {"anel_1": {"tipo": "anel", "nivel": 10}, "anel_2": {"tipo": "anel", "nivel": 12}, "amuleto": {"tipo": "amuleto", "nivel": 15}, "selo": {"tipo": "selo", "nivel": 20, "entra_na": 4}},
    "atributo": {"4": 2, "5": 2, "6": 3}, "parte_das_quedas": 0.2, "parte_de_conjunto": 0.5, "conjunto_extras_a_menos": 1, "glosa_no": ["amuleto"], "bolsa": 12,
    "conjuntos": {
      "do_sineiro": {"2": {"quando": "sempre", "faz": [{"muda": {"campo": "corpo_dura_s", "soma": 4}}]}, "4": {"quando": "corpo_gasto", "se": {"n_somados": 6}, "faz": [{"proxima_gratis": {"habilidade": "estalar"}}]}},
      "da_geada": {"2": {"quando": "sempre", "faz": [{"muda": {"campo": "em_presos", "pct": 8}}]}, "4": {"quando": "golpe_acertou", "se": {"alvo": ["queima"]}, "faz": [{"prende": {"por_s": 0.8}}], "limite": {"a_cada_s": 6.0, "por": "pessoa"}}},
      "do_carcere": {"2": {"quando": "sempre", "faz": [{"muda": {"campo": "reducao_dano", "soma": 4}}]}, "4": {"quando": "sempre", "se": {"maximo_lacaios": 3}, "faz": [{"muda": {"campo": "todo_dano", "pct": 2, "por_conta_vazia": true, "teto_pct": 14}}]}},
      "do_escrivao": {"2": {"quando": "golpe_acertou", "faz": [{"marca": {"leva_mais_de": "lacaio", "pct": 8, "por_s": 3.0}}]}, "4": {"quando": "inimigo_caiu", "se": {"com": "golpe"}, "faz": [{"lacaios_batem_ja": {}}], "limite": {"a_cada_s": 4.0}}},
      "da_colheita": {"2": {"quando": "sempre", "faz": [{"muda": {"campo": "calor_colhido", "pct": 12}}]}, "4": {"quando": "colheu", "faz": [{"muda": {"campo": "todo_dano", "pct": 6, "por_s": 8.0}}], "limite": {"pilha": 3}}}
    }
  }
}
```
A chave `atributos` vai para um arquivo e `joias` para o outro.

`invernos.json`:
```json
{
  "_leia": "Listas por nivel do mesmo Inverno: o primeiro valor e o vale de hoje. Multiplicam a conta da F, que nao muda.",
  "vida_vezes": [1.0, 1.9, 2.6, 3.3, 3.8, 4.8, 5.5],
  "dano_vezes": [1.0, 1.9, 2.2, 2.7, 3.0, 3.5, 3.8],
  "dano_em_lacaio_vezes": [1.0, 1.5, 1.8, 2.1, 2.5, 2.8, 3.0],
  "xp_vezes": [1.0, 1.3, 1.6, 1.9, 2.2, 2.6, 3.0],
  "nomes": ["", "Geada", "Neve na serra", "Fumo raro", "Lenha contada", "Noite comprida", "Sem manhã"],
  "nivel_da_peca": [3, 4, 4, 5, 5, 6, 6],
  "chance_lavrado": [0.10, 0.14, 0.16, 0.18, 0.20, 0.22, 0.24],
  "chance_reliquia": [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10],
  "_chances": "Marcado fica em 0.28; Simples e o resto. No vale, o nivel segue quedas.nivel_do_item_por_conquistas, ate 3.",
  "entra": [[], ["preparo_minimo_n1"], ["rezadeira_em_todas"], ["segundo_truque"], ["ronda_dupla"], ["duas_tramas"], ["capataz_em_todo_grupo_de_5"]],
  "arrancar_tinta_por_inverno": 30,
  "rol": {"tarefas": ["cidade_sem_cair", "cortar_trama", "tres_lugares", "chefe_em_60_s", "vigilia_com_2_ruins"], "antes_das_vigilias": {"vigilia_com_2_ruins": "tres_cidades"}, "cada": "lavrado", "todas": "glosa_1_de_3"},
  "necrologio": {"xp_por_linha": 4000, "sobe_pct": 3, "maximo": 50, "paginas_abertas": 2, "grade": 5, "comum_pct": 1, "canto_pct": 3,
    "paginas": {"coro": {"classe": "necromante", "campos": ["lacaio_dano", "lacaio_vida"]}, "cinzas": {"classe": "necromante", "campos": ["habilidade", "calor_maximo"]}, "capitulo": {"classe": "todas", "campos": ["dano", "em_presos"]}, "enfermaria": {"classe": "todas", "campos": ["reducao_dano", "calor_maximo"], "reducao_vale_parte": 0.5}}}
}
```

`vigilias.json`:
```json
{
  "_leia": "Listas por id, nunca por posicao. truque vale do degrau truque_desde em diante. Salas usam o calabouco de locais.json.",
  "salas": 4, "gente_por_sala": [6, 8], "quedas_maximas": 3, "emprestados_ao_voltar": 3, "rapida_s": 240, "degrau_rapida": 2,
  "degraus_por_inverno": 3, "alem_do_ultimo_inverno": {"vida_vezes": 1.06, "dano_vezes": 1.04}, "truque_desde": 9,
  "paginas": 3, "trocar_paginas_tinta": 5, "boas": 1, "ruins_desde_degrau": [[1, 1], [6, 2], [12, 3]],
  "premio": {"pecas": 3, "lavradas": 1, "tinta": 10, "tinta_por_degrau": 3, "glosa_do_chefe": 0.35, "glosa_certa_na_seguida": 3},
  "moldes": ["corredor", "largo", "colunas", "duas_naves"],
  "temas": {"cripta": {}, "gruta": {"abre_com": "a_lapa"}, "adega": {"abre_com": "adegas"}},
  "regras": {
    "duas_portas": {"lado": "ruim", "desde_degrau": 1, "nunca_com": ["casa_cheia"], "quando": "sala_comecou", "faz": [{"chama_gente": {"grupos": 2}}]},
    "linha_fechada": {"lado": "ruim", "desde_degrau": 1, "quando": "sala_comecou", "se": {"sala": 2}, "faz": [{"chama_gente": {"linha": 5}}]},
    "boca_que_chama": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_procissao", "voto_abade"], "quando": "sala_comecou", "faz": [{"chama_gente": {"tipo": "rezadeira", "quantos": 1}}]},
    "terra_dura": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_pira", "voto_cova_rasa"], "nunca_com": ["covas_abertas"], "quando": "sempre", "faz": [{"muda": {"campo": "corpo_dura_s", "valor": 8.0}}]},
    "noite_curta": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_mao_fria"], "quando": "a_cada_s", "se": {"longe_da_luz_m": 5.0, "calor_acima_pct": 20}, "faz": [{"calor": {"perde": 1}}], "limite": {"a_cada_s": 1.0}},
    "pe_firme": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_silencio"], "quando": "sempre", "faz": [{"muda": {"campo": "inimigo_tropeca", "valor": false}}, {"muda": {"campo": "inimigo_empurrao", "vezes": 0}}]},
    "vizinho_em_pranto": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_silencio"], "quando": "inimigo_caiu", "faz": [{"muda": {"campo": "inimigo_dano", "pct": 6, "por_s": 6.0}}], "limite": {"pilha": 5}},
    "osso_leve": {"lado": "ruim", "desde_degrau": 1, "fere": ["voto_procissao", "voto_abade"], "quando": "sempre", "faz": [{"muda": {"campo": "lacaio_vida", "pct": -25}}, {"muda": {"campo": "lacaio_velocidade", "pct": 20}}]},
    "casa_cheia": {"lado": "ruim", "desde_degrau": 1, "nunca_com": ["duas_portas"], "quando": "sala_comecou", "faz": [{"chama_gente": {"quantos": 2}}]},
    "covas_abertas": {"lado": "boa", "desde_degrau": 1, "nunca_com": ["terra_dura"], "quando": "sala_comecou", "faz": [{"corpos": {"quantos": 2}}]},
    "mao_quente": {"lado": "boa", "desde_degrau": 1, "quando": "sempre", "faz": [{"muda": {"campo": "dizimo_calor", "vezes": 2}}]},
    "sino_mudo": {"lado": "boa", "desde_degrau": 1, "quando": "sempre", "faz": [{"muda": {"campo": "reforcos", "valor": 0}}]},
    "osso_velho": {"lado": "boa", "desde_degrau": 1, "quando": "ergueu", "faz": [{"muda": {"campo": "elite", "valor": true}}], "limite": {"vezes": 1, "por": "sala"}},
    "pagina_rica": {"lado": "boa", "desde_degrau": 1, "quando": "sempre", "faz": [{"muda": {"campo": "pecas_do_premio", "soma": 1}}]},
    "tinta_fresca": {"lado": "boa", "desde_degrau": 1, "quando": "sempre", "faz": [{"muda": {"campo": "tinta_do_premio", "vezes": 2}}]}
  },
  "chefes": {
    "caseira": {"desde_degrau": 1, "truque": "mensageira", "a_cada_s": 20.0, "glosas": ["erguer", "colher", "cortejo"]},
    "estevao": {"desde_degrau": 1, "truque": "forma_linha", "com_vida": 0.5, "quantos": 4, "por_s": 12.0, "glosas": ["golpe", "sopro"]},
    "almotace": {"desde_degrau": 1, "truque": "portas_atras", "quantos": 4, "ordem_raio": 14.0, "glosas": ["avancar", "mortalha"]},
    "domingos": {"desde_degrau": 1, "truque": "tenaz_no_lacaio", "estouro_solta_m": 3.0, "glosas": ["estalar", "vala", "morte"]}
  }
}
```

#### `elementos.json`
```json
{
  "_leia": "Metros, segundos. Partes do golpe ja calculado. materia = o que a pessoa traz. f = fatia.",
  "padrao": "osso",
  "preco": 0.9,
  "acertos_do_golpe": 2,
  "acertos_em_s": 4.0,
  "no_chao_s": 1.0,
  "chefe_dura": 0.5,
  "fraco": 1.25,
  "resiste": 0.8,
  "elementos": {
    "osso": {"f": "0", "cor": "#DBD1B3", "forma": "lascas"},
    "frio": {"f": "1", "estado": "gelado", "cor": "#F2F8FF", "borda": "#8FC1FF", "forma": "cristais"},
    "fogo": {"f": "1", "estado": "chamas", "cor": "#FFF1C0", "borda": "#A8321E", "forma": "linguas"},
    "raio": {"f": "E3", "salta": {"alvos": 1, "raio_m": 3.0, "parte": 0.3}, "cor": "#FFFFFF", "borda": "#FFF0B0", "forma": "risco"},
    "podridao": {"f": "4", "estado": "mofo", "cor": "#7C7A38", "brilha": false, "forma": "tufos"},
    "luz": {"f": "E3", "so_deles": true, "lacaio_lento": 0.25, "lacaio_s": 3.0, "cor": "#FFF3D0", "forma": "aneis"}
  },
  "estados": {
    "gelado": {"lento": 0.25, "dura_s": 2.0, "descoberto": true},
    "chamas": {"parte": 0.3, "dura_s": 3.0, "no_heroi": 0.2, "no_heroi_apaga": ["colher"]},
    "mofo": {"bate_menos": 0.15, "dura_s": 4.0, "ao_cair_passa_m": 2.0, "saltos": 1},
    "molhado": {"dura_s": 4.0, "por_cima": true, "chamas_dura": 0.5}
  },
  "combinacoes": [
    {"id": "raio_na_agua", "tem": "molhado", "chega": "raio", "alvos": 2, "raio_m": 4.0},
    {"id": "gelo_quebra", "tem": "gelado", "chega_com": ["estalar", "carga", "cheio"], "parte": 0.4, "raio_m": 2.0, "a_cada_s": 6.0, "gasta": true},
    {"id": "fogo_fatuo", "tem": "mofo", "chega": "fogo", "parte": 0.5, "raio_m": 2.5, "gasta": true},
    {"id": "derrete", "entre": ["gelado", "fogo"], "vira": "molhado", "gasta": true, "antes_de": ["gelo_quebra"]}
  ],
  "rubricas": {
    "mao_morta": {"elemento": "frio", "campo": "dura_s", "soma": [0.5, 1.0], "certa_em": "nevao"},
    "vela_de_finados": {"elemento": "fogo", "campo": "parte", "soma": [0.05, 0.1], "certa_em": "queimada"},
    "ferro_de_trovoada": {"elemento": "raio", "campo": "parte", "soma": [0.05, 0.1], "certa_em": "cheia"},
    "terra_de_peste": {"elemento": "podridao", "campo": "bate_menos", "soma": [0.03, 0.05], "certa_em": "transbordo"}
  },
  "materia": {
    "palha": {"fraco": "fogo", "resiste": "raio", "quem": ["restolha", "corredeira", "vara", "caseira", "constanca"]},
    "cabo": {"fraco": "podridao", "resiste": "frio", "quem": ["cepo", "ajudante", "garca", "capataz", "estevao"]},
    "casa": {"fraco": "frio", "resiste": "fogo", "quem": ["vizinha", "fornada"]},
    "ferro": {"fraco": "raio", "resiste": "podridao", "quem": ["miliciano", "cravo", "almotace"]}
  },
  "nasce": {"pira": ["estalar", "fogo"], "mao_fria": ["golpe", "frio"], "cova_rasa": ["queima", "podridao"], "sopro": ["sopro", "frio"], "brasa_funda": ["queima", "fogo"]},
  "sem_preco": ["sopro"],
  "cidade_se_prepara": {"desde_inverno": 2, "parte_do_dano": 0.45, "parte_das_pessoas": 0.33},
  "deles": {"desde_inverno": 1, "fornada": "fogo", "cravo": "fogo", "rezadeira": "luz"},
  "manda": ["rubrica", "arma", "voto", "osso"],
  "cidades": {"desde_inverno": 1, "casal": {"icones": ["fogo"], "peso": {"fornada": 2.0}}, "vilar": {"icones": ["luz"], "anel_a_cada_s": 30.0}, "pedralva": {"icones": ["fogo", "luz"], "rezadeira_a_cada_emboscadas": 2}},
  "risco_do_raio": {"aviso_s": 1.2, "dano": 20},
  "resistencia": {"existe": ["fogo", "luz", "raio"], "teto": 0.5, "geral_teto": 0.2, "soma_teto": 0.6, "por_folego": 0.003, "luz_corta_atraso_do_lacaio": true},
  "pares": {
    "iguais": {"fogo": {"chamas_parte": 0.05}, "frio": {"gelado_dura_s": 0.5}, "raio": {"salto_m": 1.0}, "podridao": {"mofo_passa_m": 1.0}},
    "mistos": [{"entre": ["frio", "fogo"], "derrete_parte": 0.25, "raio_m": 2.0}, {"entre": ["frio", "raio"], "gelado_conta_molhado": true}, {"entre": ["podridao", "fogo"], "fatuo_raio_m": 3.0}, {"entre": ["raio", "podridao"], "salto_leva": "mofo"}]
  }
}
```

### 6.4 Save
**Fatia 0:** versão 3, como em `expansao.md`, 4: herói de um lado, mundo do outro. Depois dela:
1. **3 para 4, na fatia 1:** `pontos += soma(graus − 1) + soma(treinos)`; `graus` e `treinos` saem; `nos = {}` e `espacos` = as três de hoje. A primeira abertura mostra "A página está em branco: N pontos" e leva à árvore. Quem fechar sem gastar joga normalmente.
2. **Daí em diante, só campos novos com valor padrão**, sem outra versão:

| Fica no herói | Fica no mundo |
|---|---|
| `nos`, `espacos`; `livro`, `tinta`; `contas_ganhas`; `nomes_de` (cidades que já deram calor e ponto); `inverno_aberto`; `degrau`, `recordes`; `necrologio`; `paginas_guardadas`; `escolhas_devidas`; `rubricas` (habilidade de cada uma), `cartoes` (atributo escolhido em cada nível), `joias`, `bolsa_de_joias`, `emenda`, `letras_dobradas`, `grau_4` | `dificuldade` = Inverno; `rol`; guerra e eventos (`resistencia.md`, 10; `eventos.md`, 8) |

3. Peça antiga sem os campos novos: família de hoje, `sorte` 1,0, sem glosa, sem `atributo`, `iluminada` 0. Peça nova de nível 4 ou mais guarda `atributo` (qual e quanto); arma guarda `elemento`, `osso` se faltar. Nenhum número dela muda.
4. Vale já tomado: `inverno_aberto` 1, `contas_ganhas` = conquistas, e na fatia 2 uma escolha de glosa por cidade.
5. Nó, glosa ou família desconhecidos: o ponto volta, a peça fica sem glosa ou vai para a lista guardada.

Teste: `salvo_v2_vale_zerado.json` (nível 7, 6 pontos, 3 peças, vale tomado) passa por 3 e 4 e abre com 6 pontos, as 3 peças e as 3 cidades.

### 6.5 No código
- Nó, glosa e Necrológio são **fontes** da conta única (passo 4). A conta tem os **sete grupos** da 5.2 desde a fatia 0: cada fonte diz em que grupo soma, grupo vazio vale 1. Na 0 só o primeiro tem número, com os treinos de hoje dentro, e o resultado sai igual ao de `Heroi` agora, inteiro a inteiro. Os tetos se conferem no fim de cada grupo.
- **Elemento** viaja com o golpe: `apanhar(dano, quem)` ganha um terceiro campo, `osso` se ninguém disser. A pessoa guarda um estado, o tempo que falta e se está molhada; Gelado usa o mesmo "lento" das Letras.
- Letra, nó de regra, Voto, glosa e regra de Vigília passam pelo mesmo leitor de efeitos (seção 7.2). O jogo de hoje é o caso sem nenhum ligado.
- `Conquista` usa n (cidades já tomadas alguma vez **neste** nível do Inverno, mesmo que tenham caído); o herói usa `contas_ganhas`. Quem é dono da cidade agora é um terceiro campo. Hoje são um só: separar no primeiro passo da G1.
- Trocar Voto, raspar e mudar de Inverno: recusado em luta, dobre, atividade ou com uma marcha a 45 m.

## 7. Espaço para crescer
O caminho técnico está em `expansao.md`. Aqui, o que o desenho garante.

### 7.1 O que é de todos e o que é do necromante
| Sistema | De todas as classes | Só do necromante |
|---|---|---|
| Página | A tela, as regras de ponto, Letras e Voto como ideia; 9 nós (•); escolhas grandes | Ramos, 6 habilidades, 6 Votos, 39 nós |
| Peças | Encaixes, raridade, sorte, tinta, scriptorium; arma de elemento, resistências, pares; 13 extras | Famílias; os 4 extras de lacaio, dízimo e colheita |
| Glosas | 2 (•) | 16 |
| Elementos | Os seis, estados, combinações, Rubricas, quem é fraco a quê | Só qual Voto nasce com qual |
| Atributos e joias | Os 4, o Cheio, os espaços. Cada classe só diz o principal | Os 5 conjuntos de hoje: classe nova traz os dela |
| Mundo | Cidades, Inverno, Vigílias, Rol, chefes; Necrológio: Capítulo e Enfermaria | Necrológio: Coro e Cinzas |

**Regra (Diretor): toda classe comanda os mortos, cada uma do seu jeito**, porque tomar cidade exige lacaio. Lenha, dobre, anta e ossário valem para todas sem exceção escrita.
**Classe nova** = `classes/<id>.json` e `arvores/<id>.json`, mais famílias e glosas com o `id` dela. Ela responde a três perguntas: como o morto se levanta, quem manda nele, e o que ela paga (`recurso`).
A peça só cai com linha que a classe usa.

**Ideias de vilão, sem desenho** (corpo e história são do Estúdio de Personagens):
- **O Coletor de dízimas:** os mortos trabalham para pagar o que deviam. Marca o vivo, e quem cai marcado já se levanta cobrando.
- **A Mestra da peste:** o morto anda sozinho e espalha a doença. Ela não dá ordem: escolhe onde cada um cai.
- **O Capitão sem paga:** a companhia inteira morreu e ainda obedece ao tambor. Poucos, em formação, que ele rearma em vez de repor.

### 7.2 Efeito é feito de peças
Um poder é uma linha: `quando` (gatilho), `se` (condição), `faz` (efeitos), `limite`. São **nomes de uma lista fechada, com números**: sem conta, sem aninhar, sem linguagem dentro do JSON. Cada nome é uma função registrada.
**Glosa nova só com peças que existem não pede código.** Peça nova é uma função, e passa a servir a tudo. Só se escreve a que a fatia usa.

| Tipo | Fatias 1 e 2 | Fatias 4 e 5 |
|---|---|---|
| **Quando** | `sempre`, `golpe_acertou`, `golpe_saiu`, `habilidade_valeu`, `inimigo_caiu`, `lacaio_caiu`, `ergueu`, `colheu` | `habilidade_acabou`, `morreria`, `corpo_gasto`, `sala_comecou`, `a_cada_s` |
| **Se** | `com` (o que causou), `habilidade`, `durante`, `alvo` (preso, lento, lâmina presa, ou um estado de elemento), `n_seguidos` e `entre_eles_s`, `pegou` (quantos) | `minimo_lacaios`, `maximo_lacaios`, `n_somados`, `longe_da_luz_m`, `calor_acima_pct`, `sala` |
| **Faz** | `muda` (campo: `pct`, `vezes`, `soma` ou `valor`, e `por_s`), `estouro`, `calor`, `recarga`, `erguer`, `marca`, `alvos_mais`, `gira`, `elemento` | `queima`, `puxa`, `lento`, `prende`, `proxima_gratis`, `lacaios_batem_ja`, `prolonga`, `salva`, `chama_gente`, `corpos` |
| **Limite** | `a_cada_s`, `vezes`, `saltos` | `pilha`, `por` |

- **Votos** guardam os números em `votos`. Três pedem função própria: Pira (`gasta_corpo`), Mão Fria (`lamina`) e Silêncio (`guarda_no_livro`). Depois de feitas, valem para qualquer glosa.
- **Contra laço sem fim:** efeito nascido de efeito não dispara outro, salvo o que `saltos` permite.
- **Texto da tela** sai de um molde por glosa, com o número do sorteio no lugar. Ninguém escreve número à mão.
- Um teste lê todos os dados: nome desconhecido em `quando`, `se` ou `faz` é falha, com a linha.

### 7.3 Listas que crescem
| Lista | Onde | Para acrescentar |
|---|---|---|
| Regra de Vigília | `vigilias.json`, `regras` | Uma linha: `lado`, `desde_degrau`, `fere`, `nunca_com` e o efeito |
| Chefe | `vigilias.json`, `chefes` | Uma linha: tipo que existe em `rpg.json`, `desde_degrau`, `truque`, `glosas` |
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
| **Exército** | Até 7 | O teto de figuras é do quadro e se reparte; conta que sobra vira +8% por lacaio, como hoje. A Voz de cada um só vale para os seus |
| **Corpo** | Dele | De quem usar primeiro; o que alguém está usando fica reservado |
| **Descoberto** | Aberto por ele | Aberto por um, serve a todos: é o que faz builds diferentes se ajudarem. Cheio é de cada um |
| **Dobre** | Lacaios dele | Somam os de todos |
| **Quem eles atacam** | Até 3, ou 4 sem lacaio | O limite é por jogador, dentro dos 8 |
| **Morte** | Volta ao marco | Um companheiro levanta em 3 s; caem todos, voltam ao marco |
| **Mapa, bolsa, Página** | Param o jogo | Não param |
| **Vigília** | 3 quedas; degrau dele | 3 do grupo; cada um no **seu** degrau, até o maior que tem aberto |

Para não doer depois, desde a fatia 0: conta, prêmio e efeito **têm dono**, e nenhum efeito pergunta "o jogador", pergunta "o dono". E o golpe chega ao inimigo como **parte da vida**, calculada na conta do dono: sozinho, dá o mesmo número de hoje.

## 8. Critérios (sim ou não)
1. A árvore inteira aparece deitada em 1280 × 720 sem rolar, e todo nó tem 84 de lado ou mais.
2. Tocar num nó não gasta ponto; só o botão Escrever gasta, e nó sem requisito diz o que falta.
3. Só um Voto e só uma Letra por habilidade ficam escritos ao mesmo tempo; duas Letras, só na habilidade escolhida no nível 20 ou 30.
4. Raspar a página num marco devolve todos os pontos, sem custo, quantas vezes se queira.
5. No nível 5, com 4 pontos e nenhuma peça, os Votos Procissão, Pira e Mão Fria podem ser escritos, e cada um muda o que um botão faz ou deixa de fazer.
6. O save de versão 2 do teste abre com nível, peças, cidades e pontos certos, e a cópia dele existe.
7. Duas peças de mesmo nível, encaixe e raridade podem ter números diferentes, e a tela mostra a faixa de cada linha.
8. Raspar uma peça com glosa a põe no livro, e ela pode ser inscrita em outra peça do tipo certo sem sumir do livro.
9. A comparação mostra Golpe, Exército, Poder e Aguenta, e vestir a peça muda a ficha exatamente nesses valores.
10. O piloto fecha o vale com cada build disponível, dentro das metas da seção 5.4, e a linha de base não sai dos 3 pontos.
11. Tomadas as três cidades do vale ao mesmo tempo, uma vez, abre-se o Inverno no nível 1, Geada; as cidades voltam a ser livres e nível, peças, livro, tinta e contas ficam.
12. Repetir a conquista noutro nível do Inverno, ou reconquistar uma cidade que caiu, não dá de novo ponto, calor permanente nem conta.
13. Uma Vigília vai da porta ao prêmio em 3 a 5 min com o piloto mediano, e valem as regras mostradas na escolha.
14. Das três páginas oferecidas, pelo menos uma não tem regra que fere o Voto atual.
15. Com qualquer build, nunca há mais de 8 inimigos, 7 lacaios e 3 corpos, 150 desenhos e 250 mil triângulos; nenhum sombreador é montado durante a luta; a página fica em até 50 MB.
16. Uma glosa de teste, escrita só em dados com peças existentes, funciona e aparece na tela sem mudar código.
17. Uma classe de teste, só em dados, com o corpo do Venâncio, 1 ramo e 1 Voto, abre a Página dela e não recebe peça de outra classe.
18. Com tudo em 10, sem joia e com peças até o nível 3, `Heroi` dá os mesmos números de hoje, inteiro a inteiro, do nível 1 ao 9.
19. Do nível 1 ao 30, todo ponto escreve regra, Letra, habilidade ou um passo que muda um dos quatro números, e a cada 5 níveis, do 10 em diante, há um cartão de escolha.
20. A ficha mostra os sete grupos, e multiplicá-los à mão dá o dano que aparece. O golpe cheio brilha antes de sair, e nunca sai por sorte.
21. Quatro joias de conjunto ficam entre 95 e 110% de quatro avulsas do mesmo nível, e 2 e 2 funciona.
22. Juntar 3 peças nunca apaga uma glosa que não esteja no livro, e nunca aceita peça vestida ou travada.
23. Sem Voto, Rubrica nem arma de elemento, todo dano é osso e a linha de base do vale sai igual à de antes dos elementos.
24. Trocar a Rubrica do Estalar muda o que se vê acontecer aos inimigos, sem trocar Voto nem nó.
25. Numa foto em cinza, sem cor, distinguem-se os elementos pela forma, e nenhum se confunde com aviso inimigo.
26. Ninguém é imune: com qualquer elemento, qualquer inimigo leva pelo menos 80% do dano comum e recebe o estado.
27. Gelar e depois Estalar quebra o gelo; molhado leva dois saltos de raio; nenhuma combinação acende outra.
28. Toda peça de nível 4 a 6 mostra, logo abaixo da linha fixa, um dos dois atributos do seu encaixe com a faixa; nenhuma de nível 1 a 3 mostra.
29. Vestir uma peça com atributo muda os quatro números exatamente no que a comparação mostrou, e a tela avisa quando se ganha ou se perde um limiar.
30. Com o báculo de brasa na mão, a cabeça do cajado tem chama, o golpe comum acende gente, e o Estalar continua de osso; tomada a 1ª cidade, o jogador escolhe entre brasa e geada.
31. A ficha mostra as resistências numa linha só, com fogo, luz e raio no máximo; cada uma reduz algo que existe no jogo, e nenhuma, no teto, zera um golpe.
32. Nenhuma peça mostra mais de 6 linhas, e só sai nela o que a tabela única de 2.9 permite.
33. Com uma peça de frio e outra de raio, o raio salta mais em gente gelada, longe da água; tirar uma das duas desfaz.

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
