# A árvore da Bruxa do Fogo
**Estado: fechada no desenho, a meio na medida.** Parada em 2026-12-30 por mudança de prioridade. Tudo aqui é conta (`livro/livre_fogo.py`); nada foi jogado. Os números vivem em `livro/dados/defumadora/arvore_livre.json` e `armas.json`.

**Em uma frase:** ela acende muita gente e escolhe o chão da luta, enquanto o fogo só chega para seis pessoas de cada vez.

## Por que não é o Necromante
| | Necromante | Bruxa do Fogo |
|---|---|---|
| O dano | No impacto | Acende agora, fere depois: cerca de um terço vem das Queimaduras |
| Os mortos | Exército que o segue e obedece | Os Fechados: poucos, sem ordens, só dentro do fumo |
| O corpo de quem cai | Moeda que se gasta | Larga fumo, se caiu a arder |
| A decisão | Quando gastar os corpos | Onde pôr o fogo, e em quem juntar cinco |
| Perto dela | Tem foice e Guarda | Não tem arma de perto: empurra, fecha e engana |

## Regras dela
1. Cada acerto de fogo põe uma **Queimadura**, até cinco por pessoa, por 4 s. Um acerto novo renova todas. Cada uma tira 0,23 do dano base por segundo, sem crítico.
2. Quem tem as **cinco** leva 35% a mais de tudo o que é dela, na mesma soma do Vulnerável.
3. **Seis lumes:** ardem seis pessoas ao mesmo tempo. A sétima apaga a que tem menos. O fogo não passa sozinho de pessoa a pessoa.
4. **Lume no chão:** 0,16 do dano base por segundo e uma Queimadura; quatro manchas, no máximo. As pegadas dela são só enfeite.
5. **Fuligem e Queimadura convivem** na mesma pessoa. Fogo em quem tem Fuligem solta o fogo-fátuo: 0,18 do dano base em 2,5 m, uma vez por segundo ao todo.
6. **Os Fechados:** quatro de pé, e no máximo dois batem na mesma pessoa.
7. **Chefe:** fica Vulnerável no máximo 5 s de cada 10.
8. Mana como a do Necromante. Vida só por poção ou Roubo de vida. Leva-se uma Suprema de cada vez.
9. O teto de 50% de menos dano, a uma proteção de cada vez e a recarga maior de quem leva muitas de ferir são as de `livro/combate.md`.

## As quatro armas
| Arma | Na mão | Quando se quer | Quando não |
|---|---|---|---|
| **Varinha** | Tiros curtos a 7 m, sem parar de andar | Chefe e gente forte | Grupo cheio |
| **Orbe** | Vai a 5 m e volta; fere duas vezes | Filas, e quem gosta de se mexer entre a ida e a volta | Alvo solto e rápido |
| **Livro** | Coluna no chão a 5 m, e fica lume 3 s | Segurar uma passagem, ou cobrir o fumo | Luta que muda de lugar |
| **Cajado** | Bola lenta que atravessa e rebenta, a 7 m | Grupo grande, de longe | Um só, ou quando não pode parar |

As mesmas árvores, trocando só a arma, no nível 20 (100% é a média das quatro):
<!-- ARMAS -->
| Arma | Num só | Em 14 | Em 24 | Em 40 | Aguenta |
|---|---|---|---|---|---|
| Varinha | 109% | 87% | 82% | 82% | 100% |
| Orbe | 101% | 103% | 108% | 106% | 100% |
| Livro | 97% | 101% | 103% | 104% | 100% |
| Cajado | 93% | 109% | 107% | 108% | 100% |
<!-- FIM ARMAS -->

Orbe, Livro e Cajado ficam a poucos pontos uns dos outros em grupo: a conta erra mais do que isso. O que os separa é a forma do golpe, e só o piloto o confirma. Os tempos da Varinha são **provisórios:** `wand_1` e `wand_2` estão a ser refeitas.

<!-- PARTES -->
| De onde vem o dano, nível 20 | Num só | Em 24 |
|---|---|---|
| Golpe da arma, e o lume dele | 23% | 27% |
| Queimadura | 35% | 33% |
| Habilidades e lume no chão | 15% | 23% |
| Os Fechados | 4% | 5% |
| Fogo no fumo, e Fuligem | 3% | 4% |
| Suprema | 20% | 7% |
<!-- FIM PARTES -->

## As 12 habilidades e as 84 escolhas
<!-- ESCOLHAS -->
#### Golpe da arma
**Básica, abre no nível 1.** Cada acerto da arma põe Queimadura. O jeito de bater é o da arma.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Pega à primeira | O golpe põe mais 1 Queimadura em quem ainda não ardia | `golpe_acende` |
|  | Quem arde dá mana | Golpe em quem já arde dá 28% mais mana | `golpe_do_lume` |
| **Ajuste 2**, nível 4 | Quem arde bate fraco | Quem arde fere você 7% menos | `golpe_que_cansa` |
|  | Mais críticos | +5% de chance de crítico, em tudo o que é seu | `golpe_certeiro` |
| **Transformação**, nível 7 | Bate a andar | Atirar já não atrasa o passo. Depois de 1,5 s a andar, o golpe seguinte fere 35% mais | `golpe_a_andar` |
|  | Rebenta aos cinco | Golpe em quem tem 5 Queimaduras gasta-as e rebenta em 2 m: 0,62 vezes o seu dano | `golpe_que_rebenta` |
|  | Deixa lume | A cada 4 golpes que acertam, fica lume no chão: 1,5 m por 4 s | `golpe_que_semeia` |

#### Os Fechados
**Fumo, abre no nível 1.** Quem cai a arder larga fumo, e dele sai um Fechado: 4,2 a 5,6 de dano por golpe. Fora do fumo, deita-se.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Sai mais gente | Mais 2 Fechados de pé ao mesmo tempo, e nascem mais depressa | `fechados_a_mais` |
|  | Empurram com força | Os Fechados ferem 20% mais | `fechados_fortes` |
| **Ajuste 2**, nível 5 | Ficam à frente | Quem está ao pé de um Fechado fere você 7% menos | `fechados_a_frente` |
|  | Mãos quentes | O golpe deles põe Queimadura | `fechados_de_brasa` |
| **Transformação**, nível 7 | Acharam a porta | Andam até 3 s fora do fumo antes de se deitarem | `fechados_que_saem` |
|  | Desfazem-se em cinza | Ao deitar-se, cada um estoura em 2 m: 4 de dano | `fechados_em_cinza` |
|  | Tapam a passagem | Por cada Fechado de pé, você leva 3% menos dano, até 9% | `fechados_que_tapam` |

#### Língua de fogo
**Principal, abre no nível 1; 25 de mana.** Um sopro de fogo em leque, a 4,5 m, em até 5 pessoas: 0,95 a 1,23 vezes o seu dano e 2 Queimaduras.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Mais larga | O leque abre mais 40 graus e pega mais 1 pessoas | `lingua_larga` |
|  | Mais comprida | Chega 2 m mais longe, e fere 12% mais | `lingua_comprida` |
| **Ajuste 2**, nível 3 | Custa menos | Custa 3 de mana a menos | `lingua_barata` |
|  | Acende mais | Põe mais 1 Queimadura em cada um | `lingua_que_acende` |
| **Transformação**, nível 5 | À volta toda | O fogo sai a toda a volta, a 3,2 m, em até 8 pessoas, com 8% menos dano | `lingua_em_roda` |
|  | O chão arde | Deixa lume no chão, de 1,5 m, por 3 s | `lingua_que_fica` |
|  | Chama azul | Só pega na primeira pessoa: 22% mais dano, e mais 5% por Queimadura que ela tenha | `lingua_azul` |

#### Punhado de brasas
**Principal, abre no nível 2; 27 de mana.** Atira brasas a até 7 m: 0,65 a 0,85 vezes o seu dano, e lume no chão de 1,8 m por 4 s.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Mais largo | O lume fica 45% mais largo, e mais 1 pessoa leva o dano todo | `punhado_largo` |
|  | Arde mais tempo | O lume dura mais 1 s | `punhado_que_dura` |
| **Ajuste 2**, nível 3 | Custa menos | Custa 3 de mana a menos | `punhado_barato` |
|  | Bate ao cair | A queda das brasas fere 25% mais | `punhado_forte` |
| **Transformação**, nível 5 | Três punhados | Três lumes pequenos, de 1,2 m, cada um com 70% da força | `punhado_em_tres` |
|  | Rebenta no fim | Quando o lume acaba, rebenta: 0,72 vezes o seu dano | `punhado_que_salta` |
|  | Vai atrás | O lume anda atrás da pessoa mais forte, e ela leva 110% mais dele | `punhado_que_segue` |

#### Nuvem de zimbro
**Fumo, abre no nível 2; 32 de mana, recarga de 18 s.** Uma nuvem de 3,5 a 4,1 m por 8 a 9,6 s. Saem logo 2 Fechados, e os corpos lá dentro levantam-se. Os vivos ficam com Fuligem.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Mais larga | A nuvem fica 70% mais larga | `nuvem_larga` |
|  | Dura mais | Dura mais 1,5 s | `nuvem_que_dura` |
| **Ajuste 2**, nível 5 | Ninguém vê | Quem está na nuvem fere você 16% menos | `nuvem_que_cega` |
|  | Mais gente lá dentro | Saem mais 1 Fechados, e mais 2 cabem na nuvem | `nuvem_cheia` |
| **Transformação**, nível 7 | Fumo quente | A nuvem põe uma Queimadura a cada 0,8 s | `nuvem_quente` |
|  | Fumo pesado | Quem está na nuvem anda 30% mais devagar. Os grandes e os chefes ficam Vulneráveis | `nuvem_pesada` |
|  | Vai com você | A nuvem anda com você, 25% mais estreita. Dentro dela, você leva 15% menos dano | `nuvem_que_segue` |

#### Fole
**Fumo, abre no nível 2; 15 de mana, recarga de 8 s.** Um sopro de 6 m: 10 a 14,8 de dano, empurra 3 m, põe 1 Queimadura, e leva fumo e lume para onde aponta.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Sopra mais longe | Empurra mais 2,5 m e chega 1,5 m mais longe | `fole_fundo` |
|  | Volta depressa | Recarga 3 s menor | `fole_depressa` |
| **Ajuste 2**, nível 5 | Atiça | Põe mais 1 Queimadura em quem já arde | `fole_que_atica` |
|  | Enche os pulmões | Pegar 3 ou mais dá 23 de mana | `fole_que_enche` |
| **Transformação**, nível 7 | Puxa | Puxa para si em vez de empurrar, e quem vem fica junto por mais 2 s | `fole_ao_contrario` |
|  | Sopro de forja | Quem tem 5 Queimaduras leva 120% mais do Fole | `fole_de_forja` |
|  | Salta para trás | O sopro atira você 4 m para trás, e por 3 s você leva 30% menos dano | `fole_para_tras` |

#### Pegar fogo
**Lume, abre no nível 3; 20 de mana, recarga de 11 s.** A nuvem mirada arde de uma vez, e acaba: 36 a 52 de dano e 2 Queimaduras. Sem nuvem, um aro de fogo a 3 m de você, com 80% da força.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 4 | Aro maior | O fogo chega 35% mais longe, e mais 1 pessoa leva o dano todo | `pegar_largo` |
|  | Mais forte | Fere 35% mais | `pegar_fundo` |
| **Ajuste 2**, nível 6 | O fumo fica | A nuvem não acaba: fica com 35% da largura | `pegar_e_guardar` |
|  | Grupo dá mana | Pegar 3 ou mais dá 26 de mana | `pegar_que_enche` |
| **Transformação**, nível 8 | Arde duas vezes | 1 s depois, arde outra vez com 60% da força | `pegar_duas_vezes` |
|  | Vira braseiro | Fica lume no chão, de 2 m, por 4 s | `pegar_braseiro` |
|  | Clarão | O clarão dá Atordoamento por 1,5 s | `pegar_e_atordoar` |

#### Cerca de lume
**Lume, abre no nível 3; 22 de mana, recarga de 13 s.** Um risco de lume de 6 m, por 5 a 6,6 s. Os pequenos não o passam; quem lhe toca leva 14 a 20 de dano e 2 Queimaduras.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 4 | Mais comprida | Mais 4 m de comprido | `cerca_comprida` |
|  | Dura mais | Dura mais 2,5 s | `cerca_que_dura` |
| **Ajuste 2**, nível 6 | Atirar por cima | O que você atira através dela fere 20% mais | `cerca_de_atirar` |
|  | Mais quente | Põe mais 1 Queimadura, e fere 80% mais | `cerca_quente` |
| **Transformação**, nível 8 | Fecha em roda | A cerca faz uma roda de 3 m à sua volta | `cerca_em_roda` |
|  | Anda para a frente | A cerca avança 3 m e varre quem apanha | `cerca_que_anda` |
|  | Entre dois fogos | São duas, frente a frente, de 4 m cada. Quem fica no meio leva 3 de dano por segundo | `cerca_dupla` |

#### Cheiro de casa
**Cinza, abre no nível 4; 24 de mana, recarga de 19 s.** Quem está a 5 m do ponto julga que é o fumo do seu lume: larga a luta e anda para lá por 2,6 a 3,6 s. Fica um fumo pequeno.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Sente-se de longe | Chama quem está 2 m mais longe | `cheiro_longe` |
|  | Ficam mais tempo | O engano dura mais 1 s | `cheiro_que_demora` |
| **Ajuste 2**, nível 7 | Chegam moles | Quem chega fica com Fraqueza por 5 s | `cheiro_que_amolece` |
|  | Lareira acesa | Quem chega fica com 2 Queimaduras | `cheiro_de_brasa` |
| **Transformação**, nível 9 | Rebenta no fim | No fim, o fumo pequeno rebenta em 3 m: 14 de dano | `cheiro_que_arde` |
|  | Mais vezes | Recarga 40% menor, mas dura 25% menos | `cheiro_curto` |
|  | Baixam a guarda | Quem o respira fica Vulnerável por 6 s. No chefe também vale | `cheiro_de_perto` |

#### Capa de cinza
**Cinza, abre no nível 4; 15 de mana, recarga de 13 s.** Cinza quente à volta de você por 4 a 5 s: 25 a 37% menos dano, e quem bater de perto fica com Queimadura.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Devolve | Quem bater de perto leva 14 de dano e 3 Queimaduras | `capa_que_devolve` |
|  | Mais grossa | Mais 10% de dano a menos | `capa_grossa` |
| **Ajuste 2**, nível 7 | Sacode-se | Ao pôr, tira os estados e dá escudo de 7% da vida por 4 s | `capa_que_limpa` |
|  | Queima quem chega | A cada 1 s, põe Queimadura em quem está a 2,5 m | `capa_que_queima` |
| **Transformação**, nível 9 | Rebenta no fim | Ao acabar, rebenta em 3 m: 14 de dano | `capa_que_rebenta` |
|  | Brasa viva | Com a capa, tudo o que é seu fere 16% mais | `capa_de_brasa` |
|  | Pés leves | Com a capa, você anda 20% mais depressa e a esquiva volta logo | `capa_leve` |

#### Dia sem sol
**Suprema, abre no nível 6; recarga de 60 s.** O fumo cobre tudo por 8 s: 10 a 14 de dano por segundo, saem 4 Fechados, e eles só veem quem está a 2 m.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 8 | Mais comprido | Dura mais 2 s | `dia_comprido` |
|  | Mais escuro | No fumo, eles ferem você 30% menos ainda | `dia_escuro` |
| **Ajuste 2**, nível 10 | Respira fundo | Enquanto dura, dá 10 de mana por segundo | `dia_que_enche` |
|  | Todas as portas | Saem mais 2 Fechados, e ferem 35% mais | `dia_dos_fechados` |
| **Transformação**, nível 11 | Acaba em fogo | No fim, o fumo arde: 60 de dano a 6 m | `dia_que_arde` |
|  | Todos os lumes | Enquanto dura, ardem até 10 pessoas, e o fumo põe uma Queimadura por segundo | `dia_dos_lumes` |
|  | Sem guarda | Quem está no fumo fica Vulnerável, e por mais 6 s. No chefe também vale | `dia_sem_guarda` |

#### O último fole
**Suprema, abre no nível 6; recarga de 60 s.** Um círculo de fumo de 6 m à sua frente, com 4 sopros: cada um puxa todos e põe Queimadura. No último, tudo arde: 112 a 160 de dano.

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 8 | Círculo maior | O círculo cresce 1,5 m, e mais 1 pessoa leva o dano todo | `ultimo_largo` |
|  | A contagem protege | Enquanto conta, você leva 30% menos dano | `ultimo_guarda` |
| **Ajuste 2**, nível 10 | Último mais forte | O último fere 28% mais | `ultimo_fundo` |
|  | Cada sopro enche | Cada sopro dá 20 de mana | `ultimo_que_enche` |
| **Transformação**, nível 11 | Seis sopros | Mais 2 sopros, e cada sopro fere 12 | `ultimo_que_demora` |
|  | Fica o braseiro | Fica lume no chão, de 3 m, por 12 s, com o triplo da força | `ultimo_braseiro` |
|  | Cobra as brasas | O último fere mais 14% por Queimadura que a pessoa tenha | `ultimo_que_cobra` |
<!-- FIM ESCOLHAS -->

## Especializações
Duas à escolha, no nível 5 e no 10, como no Necromante: **Porta Fechada** (fumo), **Oito Lumes** (lume), **Mão na Brasa** (golpe). Cada uma tem preço.
<!-- ESPECS -->
Por medir.
<!-- FIM ESPECS -->

## O que foi medido
<!-- PIOR -->
| Pior combinação, contra o meio | Nível 5 | Nível 10 | Nível 20 | Nível 30 |
|---|---|---|---|---|
| Num só | 126% | 127% | 136% | 138% |
| Em 14 | 156% | 139% | 143% | 125% |
| Em 24 | 134% | 128% | 135% | 131% |
| Em 40 | 125% | 136% | 132% | 133% |
| Aguentar | 118% | 128% | 146% | 128% |
| Dano e defesa | 120% | 120% | 119% | 128% |
<!-- FIM PIOR -->

**Por corrigir: 156% no nível 5, contra 14.** Cajado com Mão na Brasa, Língua, Cheiro de casa, Fole e Nuvem. O teto é 150%. As outras 23 casas passam. A busca foi rasa: 4 tentativas por casa, e o normal é 8.

<!-- MEIO -->
| O resto | Nível 5 | Nível 10 | Nível 20 | Nível 30 |
|---|---|---|---|---|
| Oito em cada dez, com atenção | 90 a 108% | 90 a 109% | 88 a 109% | 90 a 110% |
| Tudo ao acaso: a do meio | 94% | 90% | 83% | 84% |
| Tudo ao acaso: uma em dez fica abaixo de | 87% | 80% | 76% | 75% |
| Dano do meio por segundo, num só / 14 / 24 / 40 | 48 / 71 / 110 / 119 | 84 / 144 / 201 / 211 | 157 / 316 / 404 / 424 | 226 / 532 / 649 / 653 |
<!-- FIM MEIO -->

<!-- QUAIS -->
| Nível | O que procurou | Contra o meio | A combinação |
|---|---|---|---|
| 5 | Num só | 126% | Varinha; Porta Fechada; Golpe da arma 1, Os Fechados 1, Punhado de brasas 1, Língua de fogo 1, Nuvem de zimbro 1 (Dura mais, Mais gente lá dentro), Cerca de lume 1 |
| 10 | Num só | 127% | Varinha; Porta Fechada; Golpe da arma 2, Os Fechados 1 (Desfazem-se em cinza), Nuvem de zimbro 1 (Fumo pesado, Mais gente lá dentro, Dura mais), Punhado de brasas 1, Cerca de lume 2 (Mais quente), Língua de fogo 1, Dia sem sol 1 |
| 20 | Num só | 136% | Varinha; Porta Fechada; Golpe da arma 4 (Mais críticos, Quem arde dá mana, Deixa lume), Os Fechados 1 (Desfazem-se em cinza), Capa de cinza 1 (Devolve, Brasa viva), Nuvem de zimbro 1 (Fumo pesado, Mais gente lá dentro), Cerca de lume 2 (Dura mais, Atirar por cima), Punhado de brasas 1 (Vai atrás, Arde mais tempo), Dia sem sol 1 (Sem guarda, Respira fundo) |
| 30 | Num só | 138% | Varinha; Porta Fechada; Golpe da arma 4 (Deixa lume), Os Fechados 4 (Empurram com força), Capa de cinza 2 (Brasa viva, Devolve), Nuvem de zimbro 2 (Fumo pesado, Dura mais, Mais gente lá dentro), Fole 2 (Sopro de forja, Atiça), Punhado de brasas 3 (Bate ao cair, Vai atrás), Dia sem sol 4 (Mais comprido, Respira fundo, Sem guarda) |
| 5 | Em 14 | 156% | Cajado; Mão na Brasa; Golpe da arma 1, Os Fechados 1 (Mãos quentes), Língua de fogo 1, Cheiro de casa 1, Fole 1 (Sopra mais longe), Nuvem de zimbro 1 |
| 10 | Em 14 | 139% | Cajado; Mão na Brasa; Golpe da arma 2 (Bate a andar), Os Fechados 1, Cheiro de casa 1, Língua de fogo 1 (Mais comprida), Fole 1 (Volta depressa, Enche os pulmões), Nuvem de zimbro 1, O último fole 2 (Cada sopro enche) |
| 20 | Em 14 | 143% | Cajado; Mão na Brasa e Oito Lumes; Golpe da arma 2 (Deixa lume, Mais críticos), Os Fechados 2 (Desfazem-se em cinza, Mãos quentes), Cheiro de casa 2 (Lareira acesa), Punhado de brasas 1 (Três punhados, Arde mais tempo), Fole 1 (Enche os pulmões, Puxa), Nuvem de zimbro 2 (Dura mais, Fumo quente, Mais gente lá dentro), O último fole 2 (Seis sopros) |
| 30 | Em 14 | 125% | Cajado; Mão na Brasa e Oito Lumes; Golpe da arma 4 (Deixa lume), Os Fechados 4 (Desfazem-se em cinza, Mãos quentes), Cheiro de casa 4 (Rebenta no fim), Fole 4 (Volta depressa, Puxa, Enche os pulmões), Nuvem de zimbro 2 (Fumo quente, Dura mais), Punhado de brasas 3 (Arde mais tempo, Três punhados), O último fole 1 (Cobra as brasas, Último mais forte) |
| 5 | Em 24 | 134% | Orbe; Mão na Brasa; Golpe da arma 1, Os Fechados 1, Fole 1 (Enche os pulmões), Cheiro de casa 1, Língua de fogo 1 (O chão arde), Pegar fogo 1 |
| 10 | Em 24 | 128% | Orbe; Mão na Brasa e Oito Lumes; Golpe da arma 2 (Bate a andar), Os Fechados 1 (Desfazem-se em cinza), Língua de fogo 1, Nuvem de zimbro 2, Fole 2, Cheiro de casa 1 (Rebenta no fim), O último fole 2 |
| 20 | Em 24 | 135% | Cajado; Mão na Brasa e Oito Lumes; Golpe da arma 3 (Pega à primeira, Deixa lume), Os Fechados 2 (Desfazem-se em cinza), Punhado de brasas 3 (Rebenta no fim, Mais largo), Nuvem de zimbro 1, Fole 2 (Enche os pulmões, Volta depressa, Puxa), Cheiro de casa 2, O último fole 2 (Último mais forte, Círculo maior, Cobra as brasas) |
| 30 | Em 24 | 131% | Cajado; Oito Lumes e Mão na Brasa; Golpe da arma 3, Os Fechados 2 (Mãos quentes, Sai mais gente, Desfazem-se em cinza), Nuvem de zimbro 3 (Fumo quente), Capa de cinza 2 (Devolve, Brasa viva), Punhado de brasas 4 (Três punhados, Bate ao cair), Fole 3 (Puxa, Volta depressa, Enche os pulmões), O último fole 4 (Último mais forte, Cobra as brasas, Círculo maior) |
| 5 | Em 40 | 125% | Orbe; Mão na Brasa; Golpe da arma 1, Os Fechados 1, Nuvem de zimbro 1, Língua de fogo 1 (À volta toda), Cheiro de casa 1, Pegar fogo 1 (Mais forte) |
| 10 | Em 40 | 136% | Cajado; Oito Lumes e Mão na Brasa; Golpe da arma 1 (Bate a andar), Os Fechados 1 (Desfazem-se em cinza), Cheiro de casa 1, Punhado de brasas 1 (Arde mais tempo, Três punhados, Bate ao cair), Fole 1 (Enche os pulmões), Nuvem de zimbro 1, O último fole 1 |
| 20 | Em 40 | 132% | Cajado; Mão na Brasa e Oito Lumes; Golpe da arma 3 (Pega à primeira, Deixa lume), Os Fechados 2 (Desfazem-se em cinza, Sai mais gente), Punhado de brasas 1 (Três punhados), Cheiro de casa 1 (Baixam a guarda), Nuvem de zimbro 3 (Mais gente lá dentro, Fumo quente), Fole 1 (Enche os pulmões, Puxa), O último fole 3 (Cobra as brasas) |
| 30 | Em 40 | 133% | Cajado; Oito Lumes e Mão na Brasa; Golpe da arma 3 (Pega à primeira, Deixa lume), Os Fechados 3 (Sai mais gente, Desfazem-se em cinza), Cheiro de casa 1 (Baixam a guarda), Nuvem de zimbro 3 (Mais larga, Fumo quente), Punhado de brasas 3 (Três punhados, Mais largo), Fole 3 (Sopra mais longe, Puxa, Enche os pulmões), O último fole 5 (Último mais forte, Cobra as brasas) |
| 5 | Aguentar | 118% | Cajado; Porta Fechada; Golpe da arma 1, Os Fechados 1 (Ficam à frente), Língua de fogo 1, Cheiro de casa 1, Cerca de lume 1, Capa de cinza 1 (Mais grossa) |
| 10 | Aguentar | 128% | Cajado; Porta Fechada e Oito Lumes; Golpe da arma 1, Os Fechados 1 (Tapam a passagem, Ficam à frente), Cheiro de casa 1 (Mais vezes), Punhado de brasas 1, Fole 1 (Salta para trás, Volta depressa), Capa de cinza 1, Dia sem sol 1 (Mais escuro) |
| 20 | Aguentar | 146% | Cajado; Porta Fechada e Mão na Brasa; Golpe da arma 1 (Quem arde bate fraco, Bate a andar), Os Fechados 3 (Tapam a passagem, Ficam à frente), Cheiro de casa 4 (Mais vezes, Ficam mais tempo), Fole 1 (Salta para trás, Volta depressa), Língua de fogo 1 (Mais comprida), Capa de cinza 3 (Sacode-se), Dia sem sol 2 (Mais escuro) |
| 30 | Aguentar | 128% | Livro; Porta Fechada e Oito Lumes; Golpe da arma 2 (Quem arde bate fraco, Bate a andar), Os Fechados 3 (Ficam à frente), Fole 4 (Salta para trás), Cerca de lume 5 (Dura mais, Fecha em roda), Nuvem de zimbro 4 (Vai com você, Ninguém vê), Capa de cinza 2 (Sacode-se), Dia sem sol 5 (Mais escuro) |
| 5 | Dano e defesa | 120% | Orbe; Mão na Brasa; Golpe da arma 1 (Quem arde bate fraco), Os Fechados 1, Capa de cinza 1, Cheiro de casa 1 (Ficam mais tempo), Fole 1, Língua de fogo 1 |
| 10 | Dano e defesa | 120% | Orbe; Mão na Brasa e Oito Lumes; Golpe da arma 1 (Bate a andar, Quem arde bate fraco), Os Fechados 1 (Tapam a passagem), Cheiro de casa 1, Língua de fogo 1, Nuvem de zimbro 1 (Vai com você, Ninguém vê), Fole 1 (Enche os pulmões), O último fole 2 |
| 20 | Dano e defesa | 119% | Orbe; Oito Lumes e Mão na Brasa; Golpe da arma 3 (Bate a andar, Quem arde bate fraco), Os Fechados 3 (Desfazem-se em cinza, Sai mais gente), Nuvem de zimbro 1 (Vai com você, Ninguém vê), Cheiro de casa 1 (Chegam moles), Língua de fogo 1 (O chão arde), Fole 2 (Salta para trás, Volta depressa, Enche os pulmões), Dia sem sol 2 (Respira fundo) |
| 30 | Dano e defesa | 128% | Cajado; Oito Lumes e Mão na Brasa; Golpe da arma 2 (Quem arde bate fraco, Pega à primeira, Bate a andar), Os Fechados 3 (Mãos quentes, Tapam a passagem), Nuvem de zimbro 2 (Dura mais, Ninguém vê, Vai com você), Cerca de lume 2 (Atirar por cima, Dura mais, Fecha em roda), Cheiro de casa 1 (Mais vezes, Ficam mais tempo, Chegam moles), Punhado de brasas 2 (Rebenta no fim, Custa menos), O último fole 3 (Cada sopro enche, Seis sopros, A contagem protege) |
<!-- FIM QUAIS -->

**Contra o Necromante, os dois sem peça lendária** (medido uma volta antes dos últimos cinco números):
| Nível | Num só | Em 14 | Em 24 | Em 40 | Aguenta |
|---|---|---|---|---|---|
| 5 | 111% | 76% | 97% | 92% | 98% |
| 10 | 100% | 88% | 105% | 97% | 105% |
| 20 | 86% | 88% | 98% | 96% | 111% |
| 30 | 78% | 96% | 101% | 95% | 106% |

**A conta contra uma luta simulada pessoa a pessoa** (também uma volta antes): no meio a conta diz 7% a mais; os extremos vão de −18% a +38%.

## Tabelas à espera da medida final
**Contra o Necromante**
<!-- CONTRA -->
Por medir.
<!-- FIM CONTRA -->

**A conta contra a luta simulada**
<!-- LUTA -->
Por medir.
<!-- FIM LUTA -->

**Uma suprema contra a outra**
<!-- SUPREMAS -->
Por medir.
<!-- FIM SUPREMAS -->

**Cada habilidade no lugar de outra**
<!-- HABS -->
Por medir.
<!-- FIM HABS -->

**Quanto vale cada escolha**
<!-- TROCA -->
Por medir.
<!-- FIM TROCA -->

## Por fazer, por esta ordem
1. Baixar o 156%: experimentar primeiro *Mão na Brasa* no nível 5 (duas Queimaduras por acerto, com o Cajado a apanhar muitos). Medir com `FUNDO=8 python3 livro/livre_fogo.py --grava`.
2. `livre_fogo.py --troca --grava`: o valor de cada escolha **não está medido com os números finais.** Na volta anterior *Rebenta aos cinco* dava 16% (o teto é 12) e baixou de 0,75 para 0,62 sem nova medida. Perdiam das irmãs: *Custa menos* (Língua), *Rebenta no fim* (Punhado), *Mais larga* (Nuvem), *Volta depressa* (Fole), *Atirar por cima* (Cerca), *Acaba em fogo* (Dia sem sol), *Último mais forte* e *Cobra as brasas* (O último fole).
3. `--lados --grava`: especializações, supremas e habilidades uma contra outra. A tabela das especializações está por medir com a Queimadura nova.
4. `--contra` e `--luta`, com os números finais. No nível 30, contra um só, ela fica a 78% do Necromante.
5. Poderes lendários, peças únicas e armaduras dela: não existem.
6. Trocar os tempos da Varinha quando chegarem os novos, e confirmar o Orbe a 5 m: a ação entregue larga-o a 3 m.
7. Desenhar os 10 ícones de `desenhos_por_fazer`.

## Encomendas ao Estúdio de Personagens, por prioridade
1. `wand_1` e `wand_2` refeitas (já em curso), a funcionar só do quadril para cima, para atirar a andar.
2. Sopro: Língua de fogo e Fole. Reserva: `attack_1`.
3. O último fole: a contagem dos sopros e o clarão. Reserva: `cast`.
4. Largar a nuvem. Reserva: `cast`.
5. Beber a poção.
6. Dia sem sol. Reserva: `cast`.

À parte, um modelo: **Os Fechados,** adultos, inteiros, de olhos fechados, com sair do fumo, andar, empurrar e deitar-se.
