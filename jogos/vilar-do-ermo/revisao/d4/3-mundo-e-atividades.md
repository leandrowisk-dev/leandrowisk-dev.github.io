# Diablo 4 por completo, parte 3: o mundo e o que se faz nele

Game designer, 26/12/2026. Versão descrita: **3.3.1, temporada 16** (15/12/2026). Quando falo de antes, digo a data.

**De onde vem cada coisa**
- Link `[P…]` ou nome entre colchetes = página oficial da Blizzard, aberta e lida agora (notas de versão, blogs, retrospectiva da beta).
- **[N]** = nossos estudos já escritos: [`diablo4-itens-mundo.md`](../diablo4-itens-mundo.md) e [`eventos-diablo4.md`](../eventos-diablo4.md).
- **(busca)** = li só o resumo da pesquisa; o site não abre nesta sessão. Vale menos.
- **(conhecimento geral)** = sei do jogo, sem página que confirme.
- **(conta)** = calculado agora sobre os nossos arquivos. **(proposta)** = número meu, palpite até se jogar.

## O que aprendemos em 10 linhas
1. **O Diablo 4 é uma roda.** Cada atividade dá uma coisa que as outras não dão, e essa coisa abre ou melhora outra atividade. O jogador não repete: circula.
2. **Há um relógio para cada tamanho de tempo.** Onda de 60 s, evento que volta em uns 5 min, Fosso de 15 min, Maré de 1 h, chefe do mundo a cada 3 h 30. Sempre há algo a acabar e algo a chegar.
3. **O campo é hostil sempre.** Limpar um lugar não esvazia a região. O que fica conquistado é o serviço (viagem, loja), não a paz.
4. **Mais denso não é sempre melhor.** Eles fizeram o mundo "denso demais" e recuaram, porque não se conseguia atravessar. Estrada para andar, fora dela para lutar.
5. **O que mais corrigiram foi tempo morto:** voltar atrás na masmorra, andar até a primeira luta, segurar botão, entregar tarefa longe. Quase toda nota de versão tem um corte destes.
6. **Uma masmorra é uma receita:** entrada com luta logo, 2 ou 3 objetivos no caminho, um evento no meio, chefe, baú. O que muda é a sala, a família e a regra.
7. **A atividade sem fim é simples e o jogador a tempera:** ondas de 60 s com um bem e um mal à escolha; degrau que sobe; chave com regras.
8. **Durante quase três anos faltou alguém dizer "e agora?".** Os Planos de Guerra (abril de 2026) resolveram com uma fila de até 5 atividades e viagem direta. É a melhor ideia do Diablo 4 atual para nós.
9. **A cidade é pausa, não destino:** serviços juntos, sem luta, visita curta. A vida dela vem de gente, som e do que o jogador mudou lá.
10. **A nossa conquista cabe nisto** se for a fortaleza do Diablo com uma segunda vida: tomar abre coisas, perder abre uma luta com prêmio, e nenhuma das duas esvazia o campo nem fecha a base.

## O que está errado no nosso jogo, por ordem de gravidade
| # | O erro | Prova | Correção |
|---|---|---|---|
| **1** | **O campo está vazio.** 6 grupos em 6,8 hectares de campo; 21 a 28 inimigos ao todo | (conta) Em linha reta pelo vale, **uma luta de campo a cada 157 s**. Contando cidades, 49 s. Contando lugares, 34 s. Três das seis estradas não têm nenhum grupo | Horda e um **Regente de densidade**: 24 postos e emboscada quando passam 12 s sem luta fora da estrada (seção 1) |
| **2** | **O jogo acaba.** O piloto toma o vale em 13 a 17 min, e o nível para em 12. Não há masmorra, degrau sem fim nem segunda região | `tecnica.md`; `rpg.json`, nível máximo 12; nenhuma linha de masmorra no código | **Ondas no adro** já, com degraus; depois a masmorra. Antes de qualquer parte nova da guerra |
| **3** | **Nada empurra para nada.** 5 dos 7 lugares só se fazem uma vez. Quase tudo paga a mesma peça sorteada | `locais.json`, `repete_s: 0` | A roda da seção 3: um prêmio exclusivo por atividade, e **Encomendas** que juntam tudo |
| **4** | **A guerra ocupa o centro do relógio.** Um ataque a cada 8 a 10 min; perder a cidade tira a viagem; **a trégua, que é prêmio, deixa o campo sem gente por 10 min**; e o papel manda as cidades recomeçarem livres a cada Tormento | `jornada.gd:645`; `resistencia.md`, 3.4 e 6; medido: 2,1 a 2,5 tramas por 20 min para quem responde | As oito regras da seção 5 |
| **5** | **O jogo só sabe dizer "vá tomar uma cidade".** Não há lista de missões, tarefa curta nem plano | `o_que_importa()`, em `jornada.gd` | Fila de 3 atividades com viagem direta (Plano da noite) |
| **6** | **Horas de vazio por desenho.** Medido: 24 a 54 min "livres" em cada hora depois da 1ª cidade. O desenho pedia **no mínimo** 20 | `tecnica.md`, "Medir a guerra" | Trocar a meta: tempo sem ter o que fazer perto de zero; sossego só na base |
| **7** | **A cidade tomada não tem ninguém.** Os moradores parados estão nos números (`gente_parada_por_lugar: 6`), mas nenhum código os lê. No mosteiro há duas pessoas | Busca no código | Seção 6: seis sinais de vida baratos |
| **8** | **Medimos a densidade errada.** `mundo-vivo.md` diz "algo a cada 2 s". Media a distância à coisa mais perto em qualquer direção, e contava nomes e lavradores que não existem no jogo | `mundo-vivo.md`, 5 e 8 | Medir **segundos entre lutas de quem anda**, com o piloto |
| **9** | **O mundo é um vale só.** 9,1 hectares; atravessa-se em 1 min 46 s. As outras três regiões são uma linha cada | `mundo.json` | Segunda região só depois da roda girar nesta. Região nova vazia só aumenta o vazio |
| **10** | **Papel grande demais, com regras que se chocam.** 11 eventos, 4 casas, 12 localidades, todos contados para 8 inimigos. Corredor de 4 m num arquivo e de 2,4 m no outro | `locais.json` e `resistencia.md`, 4.3 | Congelar o papel. Uma forma simples (círculo, ondas, masmorra) e os temas de hoje como roupa |

---

## 1. O que há por metro de mapa

**Aviso honesto:** a Blizzard nunca publicou "uma luta a cada tantos segundos", nem achei medida de confiança. O que se sabe:

| Fato do Diablo 4 | Fonte |
|---|---|
| O mundo chegou a ficar denso demais; tiraram coisas porque era difícil passar até a cavalo. Estradas ligam os lugares úteis, com espaço para sair delas | Diretor do jogo, entrevista de 2022 (busca, [80.lv][lv]) |
| Por região: 6 a 8 pontos de viagem, 3 fortalezas, 12 a 25 masmorras, 51 a 77 áreas com nome, 30 a 49 missões secundárias, 4 elites com nome | [N] |
| Densidade **aumentada** no Pesadelo e na Maré (ago. 2023), em 6 fortalezas (jan. 2025) e no Fosso (maio 2026) | [P1.x], [P2.1], [P3.0] |
| Densidade **diminuída** nas Fendas da temporada 14, só na dificuldade Normal: estava dura para quem começa | [T14] |
| Desde dez. 2025 os grupos andam menos juntos, para não caírem todos num golpe | [T11] |
| Inimigos do Pesadelo aproximados da entrada: menos tempo a andar até a primeira luta (out. 2023) | [P1.x] |
| Chance de evento dentro da masmorra: de 10% para **60%** (2023) | [Beta] |
| O campo volta a encher com o tempo; a masmorra não | Relatos de jogadores (busca) |

**A sensação (conhecimento geral, sem cronômetro):** na estrada, grupos pequenos à beira que dá para ignorar. Fora dela, um grupo quase sempre à vista. Na Maré, luta sem parar.

### O nosso vale hoje (conta)
| Medida, a 3,6 m/s | Resultado |
|---|---|
| Tamanho | 380 × 240 m. Atravessar: 106 s por 67 s |
| Grupos no campo | 6, com 3 a 5 pessoas cada; voltam 240 s depois |
| Uma luta de campo, em linha reta | A cada **157 s** |
| O mesmo, com as três cidades livres | A cada 49 s |
| O mesmo, com os 7 lugares | A cada 34 s |
| Quem só anda pelas estradas | 573 m, 4 grupos: um a cada 36 s. Vau, Feira e Poente (59 s de estrada): **nenhum** |
| Baús de campo | 3, os das carroças |
| Portas (masmorra, porão) | 0 |
| Pessoas derrubadas | 256 em 13,3 min: 19 por minuto (piloto, versão com ouro) |

*Como contei: 4.000 percursos sorteados entre pontos do campo, de 100 m ou mais, vendo que grupos passam a 9 m. Não desvia do rio nem segue a seta: serve para comparar densidades, não para prever uma partida.*

### Quanto deve haver (proposta)
| Chão | Uma luta a cada | Quantos | Papel |
|---|---|---|---|
| **Base** | Nunca | 0 | Respirar |
| **Estrada** | 20 a 25 s | 3 a 6, à beira | Viajar; dá para passar direto |
| **Campo** | 10 a 12 s | 8 a 15, com 1 elite em cada 3 grupos | Encher a bolsa a caminho |
| **Círculo de evento** | Sem parar, 90 s | Até 40 em cena | A primeira escolha do caminho |
| **Maré** | 4 a 6 s | 15 a 40 | Perigo que se procura |
| **Masmorra** | 5 a 8 s entre salas | 15 a 40 por sala | Concentrado |

| Coisa | De quanto em quanto tempo | Conta |
|---|---|---|
| Baú pequeno | 60 a 90 s | Cinco no campo, sempre em sítio com pista |
| Santuário de poder | 2 a 3 min | Quatro acesos por vez |
| Círculo de evento | 2 min de caminhada; a mesma vaga volta em 5 min | Oito vagas, três acesas |
| Porta (porão ou masmorra) | 3 min | Quatro portas no vale |
| Elite com nome | Um por paisagem, volta em 8 min | Cinco |

**Postos sozinhos não chegam (conta).** 12 postos dão uma luta a cada 43 s, já com as cidades; 24 dão 30 s; 48 dão 19 s, e aí nem se anda. Por isso são **24 postos e a regra dos 12 segundos:** fora da estrada, 12 s sem luta fazem sair um grupo do mato, a 15 m ou mais, com som antes. Nunca na base, em diálogo, abaixo de 35% de vida ou parado.
O posto volta em 90 a 120 s, só fora da vista. Limite contra laço sem fim: depois de 3 voltas em 10 min no mesmo posto, metade da experiência e do ouro.

---

## 2. O tempo: 10 minutos, 1 hora, 10 horas, 100 horas

### Os relógios do Diablo 4
| Tempo | O que marca | Fonte |
|---|---|---|
| **30 s** | Bônus de um santuário | [N] |
| **60 s** | Uma onda das Hordas; escolha a cada fim de onda | [T5] |
| **100 s** | Câmara horádrica (sala secreta com relógio) | [T9] |
| **120 s** + 10 ou 15 por elite | Cidade Inferior | [P2.0] |
| **2 a 4 min** | Evento local | [N] |
| **2 min 30, em média** | Um bônus na Torre: 4 garantidos em 10 min | [T11s] |
| **Cerca de 5 min** | Volta de um evento no mesmo lugar | (busca) |
| **10 min** | Torre | [T11s] |
| **15 min** | Fosso. Eram 10 em 2024 | [N], [T4] |
| **15 a 20 min** | Volta à cidade | [N], conclusão |
| **25 min** | Legião. Eram 30 no começo | [P1.x], out. 2023 |
| **1 h** | Maré. Nas zonas do jogo base há sempre uma | [T16] |
| **3 h 30** | Chefe do mundo. Eram 6 h; avisa 1 h e 15 min antes | [P1.x]; o intervalo segue atual (busca) |
| **2 semanas** | Uma rodada do placar da Torre (na beta) | [Torre] |
| **3 meses** | Temporada | [N] |

**A lição:** quando um relógio acaba, outro está a meio. Nós temos três, e os três são da guerra ou de eventos: 90 s de recado, 8 min de ataque, 8 min de evento grande.

### Os primeiros 10 minutos
Passos do Diablo tirados de guias (busca). **Os minutos são estimativa (conhecimento geral).**

| Min. | Diablo 4, campanha | O que ensina | Vilar do Ermo hoje | Vilar, proposta |
|---|---|---|---|---|
| 0 a 1 | Frio, uma gruta, sozinho. Lobos no caminho | Andar e bater | Mosteiro; inimigo a 12,5 m; o primeiro corpo se ergue e traz mais dois | **Fica.** É melhor que o deles: em 15 s você tem um exército |
| 1 a 2 | Mais lobos; primeira peça | Vestir | Estrada do Souto: um grupo em 79 m | Dois grupos: 5, depois 12. No segundo cai a primeira peça |
| 2 a 4 | Aldeia Nevesk, quase deserta. Gritos numa cabana | Falar; o mundo é estranho | Casal: 14 defensores, chefe, praça. Pronto aos 2,3 min (piloto) | Um **círculo** na estrada, 60 s, antes do Casal: o que é um evento |
| 4 a 8 | **Primeira masmorra**: salas, baú, chefe X'Fal | O ciclo inteiro em miniatura | Escolha tributo ou expulsar; Vilar | Casal, com mais gente. Chefe perto dos 6 min |
| 8 a 10 | Volta à aldeia; festa que acaba mal | A história vira | Primeira trama 4 min depois da conquista; Maré depois da 2ª cidade | O Casal **abre uma porta** no poço: masmorra de 3 salas, com o segundo chefe |

**O que eles fazem melhor:** o ciclo inteiro (luta, baú, chefe, prêmio, volta) cabe nos 10 primeiros minutos, uma coisa nova de cada vez. **O que fazemos melhor:** a fantasia chega em segundos.
**O nosso erro:** em 10 min o piloto já viu quase tudo o que o jogo tem.

### Até onde vai cada tempo
| | Diablo 4 | Por que continua | Vilar hoje | Vilar, meta |
|---|---|---|---|---|
| **1ª hora** | Prólogo, primeira cidade, viagem, baú; umas 2 masmorras; 1 fortaleza à vista. Nível 8 a 10 [N, estimativa] | O mapa mostra ícones que ainda não dá para usar | Vale tomado aos 13 a 17 min; depois, uns 6 ataques e o resto livre (medido pelo piloto) | Vale tomado **uma** vez, com 2 masmorras, 6 a 8 círculos e 1 partida de ondas; 1 lendário |
| **10ª hora** | Na campanha, 3º ou 4º ato: cavalo, ferreiro, joalheiro e ocultista abertos. Quem salta a história e corre está perto do nível 70 (8 a 12 h, guias, busca) | Cada sistema abriu sozinho, com uma missão | Não existe. O nível para em 12 | Tormento 1 ou 2; Encomendas e Plano todo dia; a segunda região |
| **100ª hora** | Tormento alto: Fosso para glifos, Covil para únicos, Pesadelo para melhorar, Maré para chaves; a 2ª ou 3ª classe | **Sempre falta uma peça, e sabe-se onde ela cai** | Não existe | Degraus de Ondas e de Pesadelo, únicos por chefe, segunda classe |

**Campanha:** cerca de 35 h com desvios, segundo a Blizzard; menos de 15 h para quem corre (busca, GamesRadar e GameSpot). Já em 2020, no teste interno, quem só seguia a história acabava uma região em menos da metade do tempo médio ([2020]).
**Nível 70:** guias dizem 8 a 12 h; o diretor usou 20 h como exemplo; corredores dizem 1 a 2 h na temporada 16 (busca). **Contradizem-se:** medem jogadores diferentes.

---

## 3. A roda: como uma atividade empurra para a outra

### A do Diablo 4 (temporada 16)
| Atividade | Só ela dá, ou dá melhor | Que serve para | Que leva a |
|---|---|---|---|
| **Campo e eventos** | Óbolos; peças para desmanchar | Peça às cegas no encaixe que falta | Cidade |
| **Sussurros** | Escolha de 1 entre 3 caixas; algumas têm chaves de Pesadelo e de Hordas | Chaves | Pesadelo, Hordas |
| **Maré** | Baús por encaixe; corações do ritual | Peça certa, chefe do ritual | Hordas |
| **Pesadelo** | Obducite (melhorar peças) | Peça mais forte | Fosso mais fundo |
| **Fosso** | Níveis de glifo; **abre os Tormentos** | Poder que fica | Tudo cai melhor |
| **Hordas** | Montes de material, caixa à escolha | Melhorar, ouro | Cidade, Covil |
| **Cidade Inferior** | Prêmio escolhido antes, pelo tributo | O buraco da build | Covil |
| **Covil** | Únicos de cada chefe. Lutar é de graça; **a chave abre o baú** | A peça que muda o jogo | Outra build, outra roda |
| **Chefe do mundo, Legião** | Prismas (engastes), chaves | Encaixar gemas; Covil | Covil |
| **Planos de Guerra** | Baú no fim e pontos que mudam as atividades | Fazer mais do que gosta | A próxima, com um toque |

Fontes: [N], [LoH], [T16], [T5], [P2.0], [P2.2].

**As três travas que a mantêm viva**
1. **Ninguém ensina tudo:** cada coisa tem uma fonte boa e, às vezes, uma ruim.
2. **Corrigem quem foge da roda.** Em 2023, Forgotten Souls passaram a sair de muita coisa e a Maré esvaziou; baixaram as outras fontes ([P1.x]).
3. **Tarefa em cima de tarefa.** Os Sussurros contam enquanto se faz outra coisa: toda Legião passou a ter um (2023), e no Plano de Guerra somam com qualquer atividade ([P1.x], [LoH]).

### A nossa (proposta)
Respeita a tabela já decidida em `plano.md`, 1. Uma moeda nova só: a **chave de cova**.

| Atividade | Só ela dá | Leva a |
|---|---|---|
| **Campo** | Ouro e peças para desmanchar | Ferreiro |
| **Círculo** | 1 ponto de Encomenda e o baú do evento | Encomendas |
| **Encomendas** (10 pontos) | 1 de 3 prêmios, um deles **chave de cova** | Pesadelo ou Covil |
| **Maré** | Baú do encaixe que ele escolher | Ferreiro, Encomendas |
| **Masmorra e Pesadelo** | Pedra de melhoria | Degrau mais alto |
| **Ondas no adro** | Ferro em quantidade, baú à escolha, **abre o Tormento seguinte** | Tudo cai melhor |
| **Cidade e guerra** | Limite de lacaios na 1ª vez; depois, 1 de 3 lendários e **porta de Covil** | Covil |
| **Covil** | Únicos daquele chefe | Outra build |

**Teste da roda:** para cada prêmio, perguntar "onde gasto isto, e isso me manda para onde?". Se a resposta for "em lado nenhum", o prêmio sai.

---

## 4. Como se monta uma masmorra

### A receita do Diablo 4
| Parte | Como é | O que corrigiram |
|---|---|---|
| **Peças** | Conjuntos de salas feitos à mão, montados por sorteio; a planta muda a cada vez. Planejaram mais de 150 masmorras ([2022]); guias contam 115 no lançamento (busca). Uma camada de objetos muda o tema da mesma sala | "Pouca diferença de aspecto": reviram muitas em out. 2023 |
| **Entrada** | Porta no mundo. O mapa leva direto para dentro | Antes deixava à porta. Primeiros inimigos aproximados |
| **Objetivos** | 2 ou 3 em fila. Tipos: destruir estruturas, juntar energia caída (Animus), soltar presos, levar pedra ao pedestal, limpar tudo, matar elites, achar a chave | Estruturas saíram das salas laterais para o caminho. Espera ao depositar: 3 s para 0; pedestal: 2 s para 0; soltar preso: 3 s para 1,5 s |
| **Prêmio de cada passo** | Levar pedra dá 25% de velocidade; pôr no pedestal enche vida, poções e recargas | "Cumprir objetivo cansava": deram um bem a cada um |
| **Limpar tudo** | Os últimos perdidos vêm até o jogador | Ninguém procura o último |
| **Meio** | Evento em 60% delas; santuário, baú, às vezes sala secreta | Era 10% |
| **Porta do chefe** | Abre com o último objetivo e pisca no mapa | Porta aberta passou a avisar |
| **Chefe** | Quase sempre; sala própria; baú | |
| **Voltar** | Recomeça sozinha: a de Pesadelo fecha 2 min depois de vazia (2024) | |

Fontes: [Beta], [P1.x], [2022], [P1.3], [N]. **Quanto dura:** nenhuma fonte dá minutos.
A queixa de sempre: "são todas iguais". O diretor respondeu em 2023 que a beta só mostrava uma região (busca). Resolveram com regras, famílias misturadas e salas secretas, não com mais plantas (conclusão).

### A nossa: um motor, muitas roupas
**Contradição a fechar já:** corredor de **4 m** (`locais.json`), nunca 2,4 m (`resistencia.md`, 4.3). Com horda e exército, 2,4 m vira fila e a luta some. Salas de 18 a 24 m, não de 12 a 18.

**A Lapa, 5 a 6 min (proposta)**
| Sala | O que há | Inimigos | Tempo |
|---|---|---|---|
| 1. Boca | Luta à vista ao entrar | 12 | 15 s |
| 2. Objetivo A, no caminho | Quebrar 2 lumes; cada um quebrado cala parte da sala | 30 | 45 s |
| 3. Corredor largo | Elite com poder, baú na dobra | 8 e 1 elite | 20 s |
| 4. Escolha de duas portas | Santuário ou baú, com sinal à vista | 15 | 25 s |
| 5. Objetivo B | Juntar 30 nomes de quem cai; depositar em 0 s | 50, em ondas | 75 s |
| 6. Evento, 60% das vezes | O mesmo círculo do campo | 25 | 40 s |
| 7. Chefe | Sala redonda; poções cheias à porta | Chefe e 10 | 50 s |
| Saída | Baú; porta direta para fora | | 5 s |

**A conta:** 275 s, mais 6 passagens de 8 s: **5 min 20 s**. São 150 inimigos comuns, 33 por minuto de luta. Só vale com a horda: a 19 por minuto levaria 8 min.

**O que muda de uma para outra:** família, dois objetivos entre seis, uma regra má. **Seis objetivos bastam:** quebrar lumes; juntar nomes; soltar irmãos; levar o sino; limpar; caçar três capatazes. São os mesmos dos círculos do campo: faz-se uma vez, usa-se em dois lugares.
**Regras de casa:** objetivo sempre no caminho; os 3 últimos vêm; nunca voltar por onde veio; morrer volta à porta da sala; de graça para sempre no nível comum.

---

## 5. Conquista e resistência dentro da roda

### O que o Diablo tem de parecido
**A fortaleza.** Lugar tomado por inimigos, luta feita à mão, chefe, acende-se um altar e ele vira posto com viagem, loja ou masmorra nova. Na primeira prova interna foi o que mais agradou no mundo aberto: ver o mundo mudar ([2020]). Tem dois limites que a nossa não tem: **faz-se uma vez e nunca se perde.**
Em 2024 a experiência do chefe passou a valer uma vez só, porque se repetia em grupo sem fim; e a Blizzard diz que não quer que segurar fortalezas para mais tarde seja obrigação ([P2.0]).

**Conclusão:** a nossa ideia é a deles com uma segunda vida. É o que nos distingue. Só estraga a roda quando **fecha** coisas, **interrompe** ou **esvazia**.

### As oito regras
| # | Regra | Hoje | Porquê |
|---|---|---|---|
| 1 | **São Romão nunca cai e tem tudo.** Loja, baú, ferreiro, Encomendas, Plano | Já é intocável; faltam serviços | No Diablo a base nunca some |
| 2 | **Tomar abre, não acaba.** Cada cidade abre uma masmorra, um chefe de Covil e uma família nova no campo em volta | Dá limite de lacaios, viagem, tributo | A fortaleza do Diablo revela masmorra e gente |
| 3 | **O campo é sempre hostil,** em volta da cidade dele também | Menos encontros na trégua | Vilão com o vale todo e ninguém para lutar é jogo parado |
| 4 | **Ataque é encontro marcado.** Um a cada 20 a 25 min, aviso de 5 min, ícone com relógio, 3 ondas e comandante. Vencer a 1ª onda já paga | Um a cada 8 a 10 min, marcha e reconquista | É a Legião, com motivo nosso |
| 5 | **Não ir não é castigo.** A cidade vira **Fortaleza retomada:** 4 a 5 min, mais dura, com prêmio só dela | Perde viagem, tributo e lugar frio | Perder abre conteúdo. O prêmio é um por queda, senão compensa perder de propósito |
| 6 | **A viagem fica.** Cidade retomada mantém o ponto de viagem, do lado de fora da porta. Param só tributo e bênção | O marco some | Tirar viagem é tempo morto |
| 7 | **A trégua cala só os ataques.** Campo, Maré e círculos seguem, e o tributo dobra | Encontros vencidos não voltam (`jornada.gd:645`) | Prêmio não pode ser vazio |
| 8 | **Subir o Tormento não apaga o mapa.** As cidades continuam dele, só mais duras. Recomeçar o vale é uma escolha à parte, com história e prêmio | O papel manda recomeçar livre seis vezes | No Diablo subir a dificuldade não desfaz o mundo |

**O lugar da guerra na hora (proposta):** 10 a 15%. Hoje são 11 a 24% para quem responde aos ataques (piloto). Dois ataques e uma reconquista por hora.
**O que manter como está:** a conta à vista ("a guarda aguenta até 10"), a última cidade nunca cai, o tempo parado com o jogo fechado, um recado por vez, nenhum ataque durante chefe ou masmorra.
**Tributo ou Expulsar** continua a ser escolha. Expulsar deixa a cidade fora da guerra; o Pedralva "expulso" tem de abrir as mesmas masmorras, senão a escolha pune.

### Uma hora com tudo junto (proposta)
| Min. | Faz | Empurrado por |
|---|---|---|
| 0 a 3 | Base: melhora uma peça, escolhe 3 atividades no Plano | |
| 3 a 10 | Campo até a Maré; 2 círculos | Plano 1; 4 pontos de Encomenda |
| 10 a 16 | Baú da Maré no encaixe que falta | |
| 16 a 22 | Masmorra debaixo de Vilar | Plano 2; pedra de melhoria |
| 22 a 26 | **Ataque a Pedralva:** vai, ou não | Aviso desde o min. 17 |
| 26 a 30 | Base: entrega 10 pontos, ganha uma chave | |
| 30 a 42 | Ondas no adro | Plano 3; abre degrau |
| 42 a 50 | Covil com a chave: um único | |
| 50 a 60 | Base; outro Plano, ou a Fortaleza retomada | |

---

## 6. O que torna viva uma cidade segura

### No Diablo 4
| Coisa | Como | Fonte |
|---|---|---|
| **A chegada conta** | Em Kyovashad, defesas pequenas antes, depois muralha e fosso, depois a porta. Bairro pobre encostado ao muro | [2022] |
| **Tema de um olhar** | Cada cidade é do lugar: seca e poeirenta, de pedra e colmo na costa, de madeira na serra | [2022] |
| **Ninguém luta** | Zona segura; cura e baú | (conhecimento geral) |
| **Serviços juntos** | Jogadores elogiam o baú a três passos da chegada e criticam vendedor espalhado | (busca, 2023 e fórum) |
| **Cortaram a volta inútil** | Tinham de ir à Árvore entregar Sussurros: puseram um **corvo** em cada capital (maio 2025) | [P2.2] |
| **Uma base do fim do jogo** | Temis, em Skovos, junta tudo: mesa de planos, Fosso, Torre, cubo, baú do plano | [LoH] |
| **Muda com a história** | Só vira ponto de encontro depois da cena importante. A Maré já fez sumir gente da cidade por defeito, e corrigiram | [2020], [P1.x] |
| **Outros jogadores** | Alguns na cidade, raros na estrada, muitos no evento. De propósito: gente demais tira o perigo | [2020] |
| **Gente com som** | Conversas soltas, martelo, sino, bicho | (conhecimento geral) |

Também é verdade: muitos só passam 30 s lá (conhecimento geral). **Vida que atrapalha o caminho é defeito.**

### Na nossa: duas cidades diferentes
**São Romão (base).** Viva por ofício. **Cidade tomada.** Viva de um jeito errado: é onde se sente que ele é o vilão.

| # | Sinal | Onde | Custo | Quando |
|---|---|---|---|---|
| 1 | **Os seis moradores parados** já previstos, que viram a cabeça à passagem dele | Tomada | Ligar o que está nos dados | Já |
| 2 | **Lacaio com ofício:** um varre, um toca o sino à hora certa, um carrega lenha | As duas | Corpo que existe; gesto pedido ao outro estúdio | Já |
| 3 | **A base cresce com o que ele fez.** Cada cidade traz uma pessoa, uma bancada, uma luz | São Romão | Objetos nossos | Com as Encomendas |
| 4 | **Falam do que acabou de acontecer:** o chefe caído, a cidade perdida, a peça vestida. Uma linha, sem parar ninguém | São Romão | Texto | Com as missões |
| 5 | **Uma porta que muda:** janela âmbar numa cidade cinzenta diz que ali se conspira. Tocar abre uma Encomenda | Tomada | "Lumes à janela" já existe | Depois |
| 6 | **Som por hora:** martelo do Rui, água, corvo; na tomada, quase silêncio e um sino | As duas | Som | Já |

**Regras:** da chegada ao baú, 3 s; aos outros serviços, 6 s; nenhum ataque entra na praça de serviços: decide-se à porta. Ninguém sem arma é atingido.

---

## 7. Sistema por sistema
Seis linhas cada: **O que é · Como · Sente e decide · Liga · Aqui · Fazer.** Peso entre parênteses.

### 7.1 Campanha
- **O que é:** a história que se joga uma vez, com lutas próprias.
- **Como:** prólogo, seis atos e epílogo no jogo base; mais a VoH (2024) e a LoH (2026). Cerca de 35 h (busca). Quem acabou uma vez pode saltar nas próximas.
- **Sente e decide:** curiosidade e cenário novo. Decide quando se desviar.
- **Liga:** abre cavalo, regiões, Sussurros (depois dela), Penitente ([P2.0]) e, na LoH, os Planos.
- **Aqui:** tem a meio. Três cidades e o último fogo; 13 a 17 min de piloto. A história existe no papel, com pouca cena.
- **Fazer:** adaptar. Dois atos no vale (tomar; segurar), um por região nova, saltável para sempre. **(Importante)**

### 7.2 Missões secundárias e missões-chave
- **O que é:** pedidos curtos de gente do mundo; e as que ensinam um sistema.
- **Como:** 30 a 49 por região; as de sistema abrem num nível ou lugar [N].
- **Sente e decide:** um motivo para ir ali. Pode ignorar todas, menos as de sistema.
- **Liga:** davam renome; hoje dão peças e experiência.
- **Aqui:** não tem. A seta só mostra cidade ou evento. O Telo Alvão, das missões, está escrito e não está no jogo.
- **Fazer:** copiar só as de sistema, uma por atividade, e 10 a 12 do vale contadas em 3 falas. Trinta por região, não: somos poucos e o celular pede ação. **(Essencial as de sistema; depois as outras)**

### 7.3 Regiões
- **O que é:** partes do mundo com paisagem, gente e inimigos próprios.
- **Como:** 7 hoje: 5 do jogo base, Nahantu e Skovos. O inimigo sobe com o jogador em todas. Em Nahantu, cada sub-região tem a sua família ([VoH]).
- **Sente e decide:** ir ver o que há lá. Não há ordem de força no fim do jogo.
- **Liga:** a Maré e os Sussurros mudam de região e fazem visitar todas.
- **Aqui:** uma, com 5 paisagens que mudam cor e chão, mas não os inimigos. Três outras são só nome e tamanho.
- **Fazer:** primeiro, **uma família dominante por paisagem** no vale. Depois a Serra dos Castanheiros, inteira. Região nova = história, família, 3 masmorras, 1 chefe, 1 atividade própria. **(Essencial a primeira parte)**

### 7.4 Cidades
- **O que é:** o lugar sem luta onde se gasta e se melhora.
- **Como:** serviços juntos, ponto de viagem, corvo dos Sussurros; uma base do fim do jogo, Temis (seção 6).
- **Sente e decide:** alívio e arrumação. Decide o que melhorar e para onde ir a seguir.
- **Liga:** recebe tudo o que se juntou; devolve poder e o próximo destino.
- **Aqui:** tem a meio. Mosteiro com mercadora, ferreiro e baú; cidades tomadas vazias.
- **Fazer:** adaptar como na seção 6. **(Importante)**

### 7.5 Mapa e minimapa
- **O que é:** saber onde estou, o que há e para onde ir.
- **Como:** ícones por atividade com relógio; a área abre inteira ao entrar; minimapa sempre; desde abril de 2026, mapa transparente sobre a tela e **caminho traçado** ([LoH]).
- **Sente e decide:** escolhe com o dedo. O ícone é o convite.
- **Liga:** é o painel da roda. Quem salta a campanha já recebe pontos de viagem abertos ([P2.5]).
- **Aqui:** tem mapa que pausa, névoa e seta. Não tem minimapa.
- **Fazer:** minimapa no canto; no mapa, no máximo 6 ícones de atividade, com prêmio e tempo escritos. Manter a seta. **(Essencial)**

### 7.6 Viagem
- **O que é:** saltar o caminho já feito.
- **Como:** pontos de viagem, portal para a cidade de qualquer lugar, salto direto à masmorra de Pesadelo (jun. 2023) e **para dentro** dela (out. 2023); salto ao próximo item do Plano (maio 2026) ([P1.x], [P3.0]).
- **Sente e decide:** ir e voltar sem custo.
- **Liga:** é o que cola as atividades.
- **Aqui:** tem, e bem: de qualquer lugar, com 5 s sem luta. Perde-se com a cidade.
- **Fazer:** manter; viagem nunca se perde; salto direto ao item do Plano. **(Essencial)**

### 7.7 Montaria
- **O que é:** cavalo para andar depressa.
- **Como:** missão do 4.º ato, ou nível 25 para quem saltava a campanha (2023). Cinco segundos para voltar a montar. O arranque quebra barricadas. Em 2023 e em dezembro de 2026 aumentaram a velocidade de base: demorava ([P1.x], [P3.3]).
- **Sente e decide:** liberdade, tarde demais. A queixa clássica foi o cavalo a parar em tudo (conhecimento geral).
- **Liga:** encurta o vazio entre atividades.
- **Aqui:** não tem. O vale cruza-se em menos de 2 min.
- **Fazer:** não agora. Um mapa que pede cavalo antes de ter luta é grande demais. Rever com três regiões. **(Depois)**

### 7.8 Fortalezas
- **O que é:** um lugar tomado pelo inimigo que o jogador limpa e fica amigo para sempre.
- **Como:** três por região, feitas à mão; tarefas, chefe, altar no fim. Umas viram vila, outras abrem masmorra (busca). Mais na seção 5.
- **Sente e decide:** "isto ficou assim por minha causa".
- **Liga:** viagem, vendedor, masmorras. Algumas só existem depois dela.
- **Aqui:** tem diferente e melhor: as três cidades são isto. Falta abrirem coisas.
- **Fazer:** adaptar, regras 2 e 5 da seção 5. Somar **2 fortalezas pequenas** no vale, sem guerra: arraial e castro. **(Essencial)**

### 7.9 Porões
- **O que é:** uma sala atrás de uma porta no campo.
- **Como:** um elite garantido, chance de evento e, desde o lançamento, **sempre um baú**. Na beta às vezes não havia, e corrigiram ([Beta]).
- **Sente e decide:** "entro só um minuto". Aposta sem risco.
- **Liga:** Sussurros mandam a alguns (conhecimento geral).
- **Aqui:** não tem nenhum interior.
- **Fazer:** copiar. Uma sala de 18 m com 20 inimigos, 1 elite e baú: 60 s. **É a prova técnica barata da masmorra.** Quatro no vale. **(Essencial)**

### 7.10 Masmorras
- **O que é:** corredores e salas fechados, com tarefas e chefe.
- **Como:** entrada, 2 ou 3 objetivos, evento em 60% delas, chefe, baú; planta sorteada (seção 4). Entre 12 e 25 por região.
- **Sente e decide:** concentração. Escolhe entrar já ou anotar para depois.
- **Liga:** até abril de 2026 davam aspectos para guardar; hoje servem às missões, aos Sussurros e ao Pesadelo [N].
- **Aqui:** só no papel. Zero linhas de código.
- **Fazer:** copiar a receita com o nosso tema. **(Essencial)**

### 7.11 Santuários do campo e poços
- **O que é:** objeto que dá poder por instantes; poço que enche a vida.
- **Como:** 30 s de bônus. Uns são de dano, um deles canaliza raios; os de dano passaram a escalar com a arma em 2024 ([P2.0]). Uma versão amaldiçoada chama ondas.
- **Sente e decide:** guarda para o elite ou usa já. Corre para aproveitar.
- **Liga:** acelera a luta e puxa para o grupo seguinte.
- **Aqui:** não tem. O nosso "Santuário" é outra coisa: o ponto de volta. O Moinho dá 20% por 3 min.
- **Fazer:** copiar com outro nome, **Cruz do caminho**: 5 tipos, 30 s, um toque. A nossa regra manda que só poção e Roubo de vida curem: o poço dá **poções cheias**, não vida. **(Importante)**

### 7.12 Eventos locais
- **O que é:** um círculo laranja com uma tarefa de 2 a 4 min.
- **Como:** entra-se e começa. Objetivo simples e desafio extra ("Mestria"). Acaba em elite e baú; dá óbolos. Tipos com nome nas notas oficiais: último de pé, santuário maldito, ninho, defender o carro, libertar presos, colunas antigas, baú maldito, aguentar o lugar. Em 2023 subiram a densidade de 7 e encurtaram a espera de 6 ([P1.x]).
- **Sente e decide:** desvio de graça. Tenta o extra ou só acaba.
- **Liga:** óbolos na cidade; Sussurros; Fendas entram na vaga de um evento dentro da Maré ([T14]).
- **Aqui:** tem diferente. Três eventos por região, sem desafio extra, no máximo um por vez.
- **Fazer:** copiar a forma, já decidida em `eventos-diablo4.md`: 6 círculos com desafio e baú. Se um precisa de duas frases para explicar, sai. **(Essencial)**

### 7.13 Segredos, elites com nome, duendes, Açougueiro e baús
- **O que é:** surpresas que não estão no mapa.
- **Como:** 4 elites com nome por região, com peça própria; duende que foge e larga tudo, com lendário garantido desde 2024 ([P2.0]); o Açougueiro invade a masmorra; altares escondidos; baús trancados que pedem uma chave comprada (conhecimento geral). Na temporada 15, livros de Deckard Cain em Tristram e uma ilha das vacas ficaram no jogo ([T16]).
- **Sente e decide:** larga tudo para perseguir. É a história que se conta depois.
- **Liga:** quebra a rotina de qualquer atividade.
- **Aqui:** no papel (16 nomes, raposa, berrão). Nada construído.
- **Fazer:** adaptar três: **a Carroça que foge** (duende), **um caçador que entra na masmorra** (Açougueiro), 5 elites com nome. Nomes para ler, depois. **(Importante)**

### 7.14 Maré Infernal
- **O que é:** parte do mundo que fica vermelha, cheia e perigosa.
- **Como:** matar dá cinzas, que abrem baús por encaixe. A ameaça sobe em 3 graus; no 3º o jogador fica marcado, vêm emboscadas e um campeão; morrer zera a ameaça ([P1.3]) e tira metade das cinzas [N]. Três corações chamam o chefe do ritual, e quem está perto é avisado.
  **Como chegou aqui:** 2022, só na dificuldade alta. Janeiro de 2024, 55 min por hora. Maio de 2024, desde o começo do jogo e com ameaça. **Dezembro de 2026: sempre uma ativa, cinzas que não se perdem, teto de 5.000, baú que abre na hora** ([Fim22], [P1.3], [T4], [T16]).
- **Sente e decide:** gastar já ou arriscar o baú caro. Quanto mais mata, mais vem.
- **Liga:** baús por encaixe; Sussurros próprios; corações; material de Hordas.
- **Aqui:** tem a meio. O Transbordo tem zona, moeda, três ondas e caçada, mas dura 5 min, de 2 a 4 vezes por hora, e as moedas somem com ele.
- **Fazer:** copiar a de hoje: **sempre ligada** numa parte do vale, que muda a cada 20 min de jogo; nomes que ficam, com teto; ameaça no jogador. **(Essencial, depois da horda)**

### 7.15 Sussurros
- **O que é:** tarefas pelo mapa que somam para um prêmio.
- **Como:** valem 1, 3 ou 5; com 10, escolhe-se 1 de 3 caixas. Rodam o dia todo. Entrega na Árvore ou no corvo de cada capital.
- **Sente e decide:** escolhe a caixa que lhe falta. Qualquer coisa que faça conta.
- **Liga:** é a cola: Legião, Maré, masmorra e covil têm Sussurros por cima.
- **Aqui:** não tem. Está decidido como Encomendas da cova.
- **Fazer:** copiar, e **antes da Maré**: sozinha, já dá sentido aos círculos e lugares que existem. Entrega em qualquer Santuário. **(Essencial)**

### 7.16 Legiões
- **O que é:** invasão marcada, para muitos.
- **Como:** 3 servos com tempo, depois o comandante. A cada 25 min desde out. 2023. Subiram a vida dos inimigos, porque morriam antes de o jogador bater ([P1.x]).
- **Sente e decide:** "faltam 4 min, vou". Encontro com hora.
- **Liga:** Sussurro, prismas, óbolos.
- **Aqui:** não tem; o ataque da resistência é o parente mais próximo.
- **Fazer:** **fundir.** O ataque é a nossa Legião. Não fazer a Marcha dos sinos à parte: seriam dois sistemas com o mesmo papel. **(Essencial, na forma do ataque)**

### 7.17 Chefes do mundo
- **O que é:** gigante no campo para um grupo grande.
- **Como:** a cada 3 h 30, com aviso; foge se demorar; caixa da semana. Azmodan ficou permanente e pode ser **chamado** com material ([T11]).
- **Sente e decide:** escala e espetáculo.
- **Liga:** prismas e chaves de Covil.
- **Aqui:** no papel, o Carro do Sino.
- **Fazer:** adaptar e adiar. Sem multidão, o que prende é o espetáculo: um só, **chamado pelo jogador** e não por relógio. **(Depois)**

### 7.18 Chefes de covil
- **O que é:** o mesmo chefe, repetido pela peça que só ele dá.
- **Como:** desde a temporada 8 lutar é de graça e **a chave abre o baú** no fim. Três classes de chefe. Cada um com a sua lista de únicos ([P2.2]).
- **Sente e decide:** alvo claro. "Quero esta peça, vou a este chefe."
- **Liga:** gasta as chaves da roda inteira; devolve a build.
- **Aqui:** não tem. Os chefes das cidades morrem uma vez.
- **Fazer:** copiar. Os três chefes que existem voltam numa versão de Covil, debaixo da cidade deles. Conteúdo quase pronto. **(Importante)**

### 7.19 Masmorra de Pesadelo
- **O que é:** masmorra comum com chave, uma regra boa e uma má.
- **Como:** dá Obducite; a experiência de glifo saiu daqui para o Fosso em out. 2024 ([P2.0]). Variantes: **sala secreta** de 100 s, e **três seguidas** em que as regras se somam, com chefe no fim ([T9]). Quase todos os bônus bons foram tirados em 2024.
- **Sente e decide:** ler a chave e pensar "a minha build aguenta isto?".
- **Liga:** melhora de peças; chaves vêm de Sussurros e delas mesmas.
- **Aqui:** no papel, com o nome já trocado.
- **Fazer:** copiar depois de duas masmorras comuns boas. Seis regras más. Três seguidas, mais tarde. **(Importante)**

### 7.20 O Fosso
- **O que é:** medir-se contra o relógio, sem fim à vista.
- **Como:** matar até encher a barra; portal; chefe. 15 min hoje. 150 degraus desde 2024; antes disso já tinham sido 200. Entrada livre hoje; custava material no começo. Morrer tirava 30, 60 e 90 s ([T4], [P2.0], [N]).
- **Sente e decide:** acabar depressa salta degraus. "Só mais um."
- **Liga:** glifos e **chave dos Tormentos**: o degrau 10, no nível 70, abre o primeiro ([P3.3]).
- **Aqui:** não tem.
- **Fazer:** adaptar e **não fazer agora**. Ondas no adro cumprem o papel com um lugar só. Dois sistemas de degraus, não. **(Depois)**

### 7.21 Hordas Infernais
- **O que é:** aguentar ondas numa arena.
- **Como:** ondas de 60 s; no lançamento a chave dizia 6, 8 ou 10. Entre elas, 1 de 3 ofertas, cada uma com bem e mal, que **se somam**. Moeda da partida, gasta em baús no fim, depois de três conselheiros sorteados entre cinco. 4 vidas ([T5], [P2.0]).
  **O que aprenderam:** em 2024 trocaram baús que cansavam abrir por baús que gastam tudo de uma vez. Em 2025 **reduziram** as ondas de caos, por estarem a tapar a brincadeira de montar a partida ([P2.4]).
- **Sente e decide:** ganância: mais inimigos para mais moeda.
- **Liga:** materiais em monte; chaves de Covil.
- **Aqui:** não tem. Decidido como Ondas no adro.
- **Fazer:** copiar já. No celular: **5 ondas de 45 s**, 4 escolhas, chefe: 5 min (225 s, mais 32 de escolhas e 45 de chefe). Degrau sobe ao vencer. **(Essencial, a primeira)**

### 7.22 Cidade Inferior
- **O que é:** corrida contra um relógio que se enche.
- **Como:** 120 s (eram 100); elite marcado dá 10 s, o maior 15. O tributo escolhido antes diz o prêmio. Vários andares e chefe ([P2.0], [VoH]).
- **Sente e decide:** desviar para ganhar tempo ou correr. Prêmio com nome antes de entrar.
- **Liga:** tapar o buraco da build.
- **Aqui:** não tem.
- **Fazer:** **não como sistema.** Levar duas ideias: o tempo que se ganha vira regra de Pesadelo; escolher o prêmio antes vai para o Plano. **(Depois)**

### 7.23 Cidadela Sombria
- **O que é:** masmorra difícil para grupos.
- **Como:** três alas, chefes com mecânica de conjunto; 2 jogadores no mínimo, 4 recomendados; caixa semanal; moeda para aparência ([VoH]).
- **Sente e decide:** combinar com outros. Quem joga só fica de fora.
- **Liga:** pouco. Prêmio quase à parte.
- **Aqui:** não tem, e não há grupo.
- **Fazer:** não. Obrigar a ter grupo seria erro no celular. **(Não fazer)**

### 7.24 A Torre e o placar
- **O que é:** o Fosso para competir.
- **Como:** 10 min, andares sorteados, quatro bônus garantidos, chefe. Placar por rodadas. Beta em janeiro de 2026; saiu da beta com a temporada 14 ([T11s], [Torre], [T14]).
- **Sente e decide:** cada segundo.
- **Liga:** quase só ao próprio placar.
- **Aqui:** há recordes pessoais.
- **Fazer:** não. Mostrar o **recorde próprio** nas Ondas basta. Placar pede servidor e vigilância. **(Depois)**

### 7.25 Planos de Guerra
- **O que é:** o jogador monta a lista da noite.
- **Como:** até 5 atividades entre as que o jogo oferece, com prêmio à vista: Pesadelo, Maré, Cidade Inferior, Covil, Hordas, Fosso. Acabou uma, salta para a outra; falta a chave, o jogo dá. Baú no fim. Cada atividade tem uma pequena árvore que a muda. Desde dezembro, pontos fazem sair mais o que se gosta: +200, 400 ou 600% ([LoH], [T16]).
  **O que falhou:** em grupo, cada um tinha lista diferente; corrigido em junho ([P3.1]).
- **Sente e decide:** dirige a própria sessão. A crítica elogiou justamente isto (busca, GameSpot).
- **Liga:** é a roda com um botão.
- **Aqui:** não tem.
- **Fazer:** copiar pequeno, o **Plano da noite:** 3 atividades entre 5 ofertas, 12 a 15 min, baú no fim, dá para parar a meio. Primeiro sem árvores. **(Essencial, logo que houver 3 atividades que se repitam)**

### 7.26 Dificuldades e Tormento
- **O que é:** o jogador escolhe quanto aperta e quanto ganha.
- **Como:** Normal, Hard, Expert, Penitent e Tormento 1 a 12 (eram 4 até abril de 2026; 4 "níveis de mundo" até out. 2024). O Penitent abre com o fim da campanha; o Tormento, com nível 70 e o degrau 10 do Fosso. Para T1, a vida deles sobe 719% [N].
- **Sente e decide:** subir é uma prova, não um menu. A temporada tem **masmorras-prova** de força fixa: vê-se se já se aguenta ([PTR11]).
- **Liga:** o degrau que abre a dificuldade faz tudo cair melhor.
- **Aqui:** tem a meio: Fácil, Normal, Difícil. Tormento no papel. **A guerra de recomeçar o vale está agarrada a ele.**
- **Fazer:** copiar. Tormento 1 a 6, aberto por degrau das Ondas (3, 6, 10, 15, 21, 28; proposta). Sem recomeçar o mapa. Seis bastam: o 12 deles tem números que ninguém lê. **(Essencial)**

### 7.27 Renome, Patente e provas (fora do roteiro, mas move o mundo)
- **O que é:** um caderno de "o que já fiz aqui", com prêmio.
- **Como:** pontos por área, altar, missão, masmorra e fortaleza, em 5 degraus por região. Cansava repetir a cada temporada; guardaram-no entre temporadas em 2023 e tiraram-no do reino sazonal em dez. 2025, trocado por **Patente**, com tarefas e uma masmorra-prova ([P1.x], [P2.5]).
- **Sente e decide:** completar uma região.
- **Liga:** explorar dava pontos de habilidade.
- **Aqui:** não tem.
- **Fazer:** uma página por região com 8 tarefas e 1 prêmio que fica para sempre, sem repetir nunca. **(Importante, depois das Encomendas)**

### 7.28 Ondas de Ódio, Fendas e pesca (os mais novos)
- **O que é:** Ecos do Ódio: ondas sem fim, com um bilhete raro; teto de 150 desde junho ([LoH], [P3.1]). Fendas: círculo que se mantém aberto matando; quanto mais tempo, mais prêmio ([T14]). Pesca: descanso ([LoH]).
- **Como:** na Fenda, matar guardas abre um anel; matar mais mantém-no aberto. Nos Ecos, as ondas sobem até o jogador cair.
- **Sente e decide:** a Fenda é a melhor das três: **o jogador puxa a sorte.** Dos Ecos, a crítica disse que se parece com as Hordas (busca, Game Rant).
- **Liga:** a Fenda cai na vaga de um evento e pode chamar um gigante.
- **Aqui:** a Carvoaria já tem este coração: ficar mais é ganhar mais e chamar mais gente.
- **Fazer:** a Fenda vira o 7º círculo, com a regra da Carvoaria. Ecos e pesca, não. **(Depois)**

---

## 8. O que decidir

### A ordem que recomendo
| # | Faz-se | Reaproveita | Pronto quando |
|---|---|---|---|
| 1 | **Horda no campo,** 24 postos e a regra dos 12 s; família por paisagem | Prova `horda/`, elenco de hoje | O piloto fora da estrada nunca passa 15 s sem inimigo |
| 2 | **Guerra no lugar dela:** trégua com campo cheio, viagem que não se perde, ataque a cada 20 a 25 min | `jornada.gd`, `resistencia.json` | Tempo em guerra de 10 a 15% da hora |
| 3 | **Seis círculos** com desafio e baú | Eventos e ações de hoje | Entende-se cada um em 2 s, sem texto longo |
| 4 | **Ondas no adro,** com degraus | Horda, chefes | Alguém joga três partidas seguidas por vontade |
| 5 | **Encomendas,** logo a seguir ao minimapa | Tudo o que já existe | A tela diz sempre três coisas para fazer, com prêmio |
| 6 | **Porão, depois masmorra,** com os objetivos dos círculos | Círculos | Duas plantas seguidas não parecem a mesma |
| 7 | **Maré sempre ligada** | Transbordo | Dá para ir a qualquer hora |
| 8 | **Covil, Tormento, Plano da noite** | Chefes, Ondas | A roda da seção 3 fecha |
| 9 | **Segunda região,** com a roda inteira | Regras de `expansao.md` | Muda inimigo, objetivo e chefe, não só a cor |

**Muda em relação a `eventos-diablo4.md`:** Encomendas antes da Maré; a Marcha dos sinos funde-se com o ataque; círculos antes das Ondas, porque os objetivos deles são as peças de tudo.
**Congela:** 8 dos 11 eventos, casas de serra e adegas, Cadernos, assembleia, Fosso à parte. Os temas (cheia, neve, queimada, sinos) ficam como roupa da Maré e dos círculos.

### Uma expansão, no molde deles
Cada uma das duas trouxe região, campanha, classe, família de inimigos, atividade nova e um sistema de poder; e deu melhorias de graça a todos ([VoH], [LoH]). O nosso pacote: **1 região, 1 classe, 1 família, 3 masmorras, 1 chefe de Covil, 1 atividade que entra na roda.** Se a atividade não der algo que leve às outras, não entra.

### Critérios (sim ou não)
1. O piloto que anda fora da estrada encontra inimigo em 15 s ou menos, 9 vezes em 10.
2. Na trégua, um grupo vencido no campo volta do mesmo jeito.
3. Perder uma cidade não tira nenhum ponto de viagem nem serviço da base.
4. Em qualquer momento a tela mostra três coisas para fazer, com o prêmio e o tempo de cada uma.
5. Com o vale todo dele, uma hora de jogo tem menos de 5 min sem atividade à escolha a 60 s de distância.
6. Cada atividade que se repete dá pelo menos uma coisa que nenhuma outra dá.
7. Na masmorra, nenhum objetivo obriga a voltar por uma sala vazia.
8. Nos primeiros 10 min o jogador faz um círculo, toma uma cidade e entra numa porta.
9. Subir o Tormento não muda o dono de nenhuma cidade.

---

## 9. Lacunas

**Não achei fonte**
- **Segundos entre lutas, baús, eventos ou portas no mapa do Diablo 4.** Nem número oficial nem medida de jogador. O que proponho na seção 1 é desenho meu. Para saber de verdade, alguém tem de cronometrar 10 min de um vídeo de jogo: é a melhor hora de trabalho que se pode gastar nisto.
- Quantos inimigos há por grupo ou por tela, e quanto dura em média uma masmorra ou um porão.
- Tamanho do mapa em metros e velocidade do herói e do cavalo.
- Os minutos exatos do prólogo: a ordem vem de guias, os tempos são estimativa.
- Quantos Sussurros há ao mesmo tempo e de quanto em quanto mudam: só "ao longo do dia".
- Regra de hoje dos baús trancados e chance atual do Açougueiro; a de 1 em 50 é contagem de 2023.
- Gente, falas e sons das cidades: não há texto oficial que descreva como as fizeram viver. Temis só está descrita em anúncio.

**Antigo, e não confirmado para hoje**
- Legião a cada 25 min (outubro de 2023).
- Montaria no nível 25 para quem salta a campanha (novembro de 2023).
- Volta de evento em 5 min (guia da época do lançamento).

**Fontes que se contradizem**
| Assunto | Uma diz | Outra diz | Fico com |
|---|---|---|---|
| Maré | 55 de cada 60 min [N] | Uma hora inteira, sempre uma ativa ([T16]) | A oficial, de dezembro de 2026 |
| Fosso | 10 min ([T4], 2024) | 15 min ([N], dez. 2026) | 15: mudou no caminho |
| Quantas masmorras | Mais de 150 ([2022]) | "Mais de cem" ([Beta]); 115 (busca) | Mais de cem no lançamento; hoje, mais |
| Campanha | 35 h (Blizzard, busca) | 13 a 32 h (críticos, busca) | 35 com desvios, 15 a correr |

**Do nosso lado**
- As contas da seção 1 saem dos arquivos, não do jogo a correr. O piloto precisa de medir segundos entre lutas.
- Os tempos de piloto são de quem nunca se perde: gente leva mais. Nenhum foi medido com horda.
- A horda ainda é prova. Se o celular não aguentar 40 em cena, os números de grupo, a masmorra e as Ondas descem juntos.
- Não li o que as partes 1, 2 e 4 dizem: prêmios e chefes têm de ser cruzados com elas.

[lv]: https://80.lv/articles/diablo-iv-devs-talk-the-game-s-open-world
[N]: ../diablo4-itens-mundo.md
[2020]: https://news.blizzard.com/en-us/article/23463858/diablo-iv-quarterly-updatejune-2020
[2022]: https://news.blizzard.com/en-us/article/23788294/diablo-iv-quarterly-update-march-2022
[Fim22]: https://news.blizzard.com/en-us/article/23827587/developer-update-closed-end-game-beta-draws-near
[Beta]: https://news.blizzard.com/en-us/article/23938289/diablo-iv-open-beta-retrospective-transforming-feedback-into-change
[P1.x]: https://news.blizzard.com/en-us/article/24092662/diablo-iv-patch-notes-1-0-1-2
[P1.3]: https://news.blizzard.com/en-us/article/24140806/diablo-iv-patch-notes-1-3-1-5
[P2.0]: https://news.blizzard.com/en-us/article/24140808/diablo-iv-patch-notes-2-0
[P2.1]: https://news.blizzard.com/en-us/article/24171214/diablo-iv-patch-notes-2-1
[P2.2]: https://news.blizzard.com/en-us/article/24196854/diablo-iv-patch-notes-2-2
[P2.4]: https://news.blizzard.com/en-us/article/24222917/diablo-iv-patch-notes-2-4
[P2.5]: https://news.blizzard.com/en-us/article/24244466/diablo-iv-patch-notes-2-5
[P3.0]: https://news.blizzard.com/en-us/article/24271857/diablo-iv-patch-notes-3-0
[P3.1]: https://news.blizzard.com/en-us/article/24287406/diablo-iv-patch-notes-3-1
[P3.3]: https://news.blizzard.com/en-us/article/24316980/diablo-iv-patch-notes
[T4]: https://news.blizzard.com/en-us/article/24077223/galvanize-your-legend-in-season-4-loot-reborn
[T5]: https://news.blizzard.com/en-us/article/24119591/slay-endless-demons-in-season-of-the-infernal-hordes
[T9]: https://news.blizzard.com/en-us/article/24215863/purge-the-sins-of-the-horadrim
[T11]: https://news.blizzard.com/en-us/article/24244465/vanquish-the-lesser-evils-in-season-of-divine-intervention
[T11s]: https://news.blizzard.com/en-us/article/24243142/sanctuary-ignites-with-itemization-systems-changes
[PTR11]: https://news.blizzard.com/en-us/article/24242857/the-2-5-0-ptr-what-you-need-to-know
[Torre]: https://news.blizzard.com/en-us/article/24247514/dominate-the-tower-and-leaderboards-beta
[T14]: https://news.blizzard.com/en-us/article/24268702/hunt-the-death-cult-in-season-of-death-awakening
[T16]: https://news.blizzard.com/en-us/article/24316979/advance-the-war-against-death-in-season-of-tyraels-gambit
[VoH]: https://news.blizzard.com/en-us/article/24128995/delve-deeper-into-nahantu-with-mercenaries-dark-citadel-and-more
[LoH]: https://news.blizzard.com/en-us/article/24267729/prepare-for-the-reckoning-lord-of-hatred-draws-near
