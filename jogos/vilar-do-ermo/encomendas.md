# Vilar do Ermo: encomendas ao Estúdio de Personagens

**Regra do usuário:** arma, armadura e joia só vão a modelo depois de ele ver o concept art e aprovar.

Lista única. Substitui a seção 14 do `gdd.md`. Toda pessoa, animal e lacaio do jogo é feito lá; o jogo só usa o que chega pronto.
A ordem é a prioridade. História e nomes novos passam pelo Roteirista de lá; aqui está só o que o jogo precisa.

## Só o essencial (2026-12-25, pedido do usuário): vale sobre tudo o que está abaixo
| # | O quê | Etapa |
|---|---|---|
| 1 | `drink` e o frasco da poção | B1a |
| 2 | `staff_bolt` | B1b |
| 3 | Pinturas a escolher pelo usuário: Do Claustro e Foice | B1b, 3 |
| 4 | ~~Varinha, com `wand_1` e `wand_2`~~ **no jogo** | 2v |
| 5 | Marinha, a Corredeira | B1b em diante |
| 6 | Mercador, ferreiro e quem dá missões, no corpo do lacaio | B3, B4 |
| 7 | Uma armadura com pano próprio | 3 |
| 8 | Lobo | R3 |
| 9 | Gralha | R3 |

**Acabar e parar:** Livro Proibido (só modelo), `hit` do Egas, conceito do Couro da Cova.
**Em pausa:** Senhorinha, Brás, Elvira, Garcia, Mécia, mais rendições, cão, ovelha, javali, variantes de arma, peças soltas, únicos, segunda armadura com pano, objetos da outra mão, as outras Ultimates e `sink`, as outras cinco classes, retoques e trabalho.
**Cancelado:** níveis 2 a 6 de visual, `clap_*`, `attack_light_*`.

### Depois do essencial (2026-12-26, combinado com o outro estúdio): vale sobre a linha "Em pausa"
Os nove de cima chegaram; o Livro Proibido está a receber as ações. Nada disto trava as próximas etapas: faz-se um de cada vez.
| # | O quê | Falta | Etapa |
|---|---|---|---|
| 1 | Brás, o Ajudante | aprovado | G2/R1, ou antes |
| 2 | Elvira, a Vizinha | aprovada | G2/R1 |
| 3 | Garcia, o Miliciano | aprovado | G2/R1 |
| 4 | ~~Besta do Ossário e `ult_ossuary`~~ **no jogo**, os dois juntos em `revisao/imagem/venancio-e-besta.jpg`: 3,5 m, 12 s em cena, pisa a cada 1,5 s | tudo, juntos | 4, depois da primeira masmorra |
| 5 | Mécia, que **não luta** (`idle-loop`, `walk-loop`, `alert`, `refuse`) | modelo em diante | assembleia, fim da história |
| 6 | **Lacaio lobo**, de osso, no esqueleto do lobo dos vivos: `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `death`, `spawn`; até 4 mil triângulos | tudo. Até lá o corpo do lobo só estoura e dá mana (`rpg.json`, `lobo.ergue`) | quando houver folga |

O chefe da R3 (a Lapa) é o Martim, já entregue.

`ult_white_night` já está pronta, no `venancio_acoes.glb` de 2026-12-26: a etapa 3 tem as ações das duas primeiras Ultimates.

**Seguem em pausa:** cão (o primeiro a voltar), ovelha, javali, `sink`, outras Ultimates, outras classes. **Armas e armaduras novas:** nenhuma até a etapa 5; depois, concept art primeiro.

## Armas novas do Necromante (2026-12-25): primeiro o desenho
Os desenhos por fazer estão em [livro/conceitos.md](livro/conceitos.md), por ordem: Varinha, Grimório, Rolo dos mortos, Candeia, Relicário.
| O quê | Pedido | Leva |
|---|---|---|
| ~~**Varinha**~~ **no jogo** | Concept art de duas ideias; depois modelo. Duas ações: `wand_1` e `wand_2`, efeito 0,12 s, repetem a cada 0,35 s | 5 |
| **Grimório** | Concept art de duas ideias; a preferida é o livro da cintura, aberto na mão esquerda. Segundo corpo, sem o livro à cintura. Três ações, e só três: `book_page` (0,35 / 0,60 / 0,90 s), `book_command` (0,35 / 0,60 / 1,10 s), `book_cast` (0,45 / 0,70 / 1,10 s): efeito, cancela, dura. O braço esquerdo das três `*_light` a segurar o livro | 5 |
| **Rolo, Candeia, Relicário** | Concept art; pendem da anca | 6 |
| **Foice de corrente** e **Varinha de três pontas** | Variantes das aprovadas: pedir quando a leva chegar. Sem ação nova | 7 e 8 |

**Parar:** `clap_1`, `clap_2`, `clap_strong` (Matraca) e `attack_light_1` a `attack_light_4` (Raspadeira). As duas armas saíram do jogo. São sete ações a menos e cinco a mais.
História do **Caçador Sombrio** (Nuno Teixedo) conferida pelo Roteirista em 2026-12-25. **Mais tarde, com a classe dele:** o cervo de osso de 3 m, da Ultimate, e os perdidos, que podem ser o lacaio de hoje com outra roupa.

## Regras de entrega (valem para todos)
| | Pessoa e lacaio | Animal que luta | Animal grande de ambiente | Animal miúdo |
|---|---|---|---|---|
| Triângulos, no máximo | 5.000 (lacaio 4.000) | 2.500 (urso 4.500) | 2.500 (ovelha 1.200) | 150 |
| Malha e material | 1 e 1 | 1 e 1 | 1 e 1 | 1 e 1 |
| Textura | 512 | 512 | 256 | 128, uma para todos os miúdos |
| Esqueleto | Mixamo, como os de hoje | **Próprio de animal** | **Próprio de animal** | Nenhum |
| Ossos, no máximo | 64 | 32 | 28 | 0 |
| Arquivo `_leve.glb` | até 1,2 MB (lacaio 1,5) | até 0,6 MB | até 0,5 MB | até 0,05 MB |

- **Quadrúpede e ave não usam o esqueleto humano nem o Mixamo.** São 4 esqueletos novos, cada um para uma família:
  | Família | Quem usa | Reaproveita |
  |---|---|---|
  | **Canino** | lobo, cão, raposa, lobo de osso | Todos os movimentos; muda proporção e malha |
  | **De casco** | boi, mula, ovelha, cabra, corço, boi de osso | Parado, andar, correr, susto; ajustar passo pelo tamanho |
  | **Pesado** | javali, urso, e os de osso | Só parado e andar; os golpes são diferentes |
  | **Ave** | garça | Miúdos não usam |

  Mesmos nomes de osso dentro da família. Víbora: cadeia simples de até 12 ossos.
- **Nomes exatos:** `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`. Outros nomes aparecem no item.
- **Entregar** `_leve.glb`, a velocidade em m/s de andar e correr, e o segundo exato do acerto. Chão opaco, no lugar (sem sair do ponto).
- **Miúdo:** 2 formas no mesmo arquivo (pousado e voando ou correndo) e a asa ou pata marcada na cor do vértice: 0 parado, 1
  mexe. O jogo faz o movimento e desenha o bando inteiro de uma vez.
- **Versão corrompida:** o jogo troca a cor. Só pedir malha nova onde está escrito.
- **Sem sangue, ferida nem carne exposta.** Verde-água só em quem é do Venâncio. Só adultos.
- **Animal de camponês não tem `death`:** ele foge, com `run-loop`.

## O que já chegou (24/12) e está em jogo
Do ramo do Estúdio de Personagens, commit `0ffcd33`, fixo em `projeto/dados/elenco.json`.
| Quem | Acerto real (desejado) | Como ficou no jogo | Ainda falta |
|---|---|---|---|
| **Sancha, a Garça** | flecha sai em 0,70 s (0,90) | Segura a mira por 0,5 s | `walk_back-loop`: ela recua correndo de costas viradas. Textura final da flecha |
| **Martim, o Vara** | 0,40 s (0,60) | Segura o forcado atrás por 0,4 s | |
| **Maria, a Fornada** | 0,43 s (0,65 e 0,85) | Segura a pá no alto por 0,45 s | `attack_2`, o giro largo: hoje a varrida é o único golpe |
| **Domingos, o Cravo**, corrigido | 0,40 s | Segura 0,25 s; se pega, emenda outro golpe igual | A tenaz já não prende na animação: um `attack_2` de quem segura e bate seria melhor |

Para todos os próximos: o tempo do acerto pode ser curto, mas **peçam uma pose de antecipação que aguente ficar parada 0,3 a 0,5 s** (arma no alto
ou atrás, peso assentado, pano calmo). O jogo para ali para avisar. E escrevam o acerto sempre do mesmo jeito no `animacao.md`: `acerto em 0,40 s`.

## Primeira leva (até 6): o que mais muda o jogo pelo menor trabalho
| # | O quê | Por que agora | O que falta |
|---|---|---|---|
| 1 | **Martim, o Vara** | Alcance longo | **Chegou** |
| 2 | **Maria, a Fornada** | Fecha rua | **Chegou**, sem `attack_2` |
| 3 | **Lobo** | Primeiro animal que luta; cria o esqueleto canino | Tudo |
| 4 | **Cão de guarda** | Mesmo esqueleto e movimentos do lobo; dá alarme a casais e ao arraial | Malha, `alert` latindo |
| 5 | **Gralha** | 150 triângulos, sem esqueleto; faz o mundo parecer vivo e marca a terra tomada | Tudo, mas é pequeno |
| 6 | **Venâncio leve com os kits** | Dobra o exército, de 7 para 14, e abre espaço para animais | Reduzir o que já existe |

Fora da leva, também chegaram **Sancha, a Garça** e a correção do **Domingos**.

## Lista completa

### A. Já começados: terminar
Mesmas 7 animações para todos: `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death`.

| Nº | Quem | Por que o jogo precisa | Em que pé está (23/12) | Acerto desejado | Tamanho | Além das 7 |
|---|---|---|---|---|---|---|
| 1 | **Martim Peres, o Vara**, lavrador de forcado | Alcance de 2,4 m, passa por cima da primeira fila | **Chegou** | 0,60 s | 1,84 m | |
| 2 | **Maria Afonso, a Fornada**, padeira de pá | Ocupa a rua inteira; chefe de beco | **Chegou**, falta `attack_2` | 0,65 s a estocada | 1,76 m | `attack_2`: giro largo, 0,85 s |
| 3 | **Venâncio leve**, o jogador | Hoje usa até 107,7 mil triângulos e 43 desenhos de uma cena de 250 mil e 150 | A versão cheia está aprovada | os de hoje: 0,33 s, `cast` 0,70 s, `summon` 1,27 s | o de hoje | Mantém as 10 ações. **Até 30 mil triângulos e 8 desenhos, com kit vestido**; kits 1 a 3 primeiro |
| 4 | **Domingos Vasques, o Cravo**, ferrador | Já é o chefe da ponte | **Chegou corrigido** | um golpe só, 0,40 s | 1,68 m | |
| 5 | **Sancha Rodrigues, a Garça**, caçadora de arco | Primeira que ataca de longe: obriga a mandar o exército. O que mais muda a luta | **Chegou**, falta `walk_back-loop` | flecha sai em 0,90 s | 1,75 m | `walk_back-loop`; flecha solta, até 60 triângulos |
| 6 | **Pero Anes, o Moinha**, velho do mangual | Golpe em área, lento | Falta animar | 0,80 s | 1,60 m | |
| 7 | **Afonso Pires, o Pedrisco**, pastor de funda | Atira e foge; anda com ovelhas | No modelo | pedra sai em 0,75 s | 1,58 m | pedra solta, até 20 triângulos |
| 8 | **Catarina Esteves, a Rã**, lavadeira de batedor | Defende o vau; bate duas vezes, no lacaio | Nos materiais | 0,50 e 0,80 s | 1,50 m | |
| 9 | **Guiomar Nunes, a Tranca**, taberneira de escudo | Bloqueia de frente: obriga a cercar | Nos materiais | empurrão 0,45 s, cutelo 0,85 s | 1,60 m | `block-loop` |

### B. Animais, primeira parte
| Nº | Quem | Por que o jogo precisa | Aparência essencial | Animações | Acerto | Tamanho |
|---|---|---|---|---|---|---|
| 10 | **Lobo ibérico** | Matilha que rodeia e pega o lacaio solto | Magro, pardo, dorso escuro, máscara clara; cabeça baixa | as 7 (`alert` = uivo, 1,5 s) | 0,40 s | 0,70 m no ombro |
| 11 | **Cão de guarda**, tipo mastim da serra | Alarme de casal, rebanho e arraial | Largo, pelo grosso, claro ou malhado, coleira de couro; não parecer lobo | `idle-loop`, `walk-loop`, `run-loop`, `attack`, `hit`, `alert` (latido, 0,8 s), `sit-loop` | 0,37 s | 0,75 m |
| 12 | **Gralha** | Aviso e marca da corrupção | Preta, bico curto; asa aberta larga vista de cima | Nenhuma: 2 formas | | 0,45 m |
| 13 | **Ovelha** | Pasto vivo; multidão que fecha passagem | Lã suja, cor de pão, cabeça escura; de cima, um novelo | `idle-loop` (pasta), `walk-loop`, `run-loop` | | 0,65 m |
| 14 | **Javali** | Investida que se desvia; quebra a formação | Cunha alta na frente, cerdas escuras, presas curtas | as 7, mais `charge-loop` e `stun-loop`; `alert` risca o chão, 0,7 s | 0,70 s da partida | 0,80 m |
| 15 | **Boi de arado**, vermelho, de chifre largo | Dá vida ao campo; espantado, abre caminho | Chifre em lira, pescoço forte, canga numa peça solta | `idle-loop`, `walk-loop`, `run-loop`, `alert` | | 1,35 m |
| 16 | **Mula de carroça** | Foge com o baú; dá prazo à luta | Parda, orelha comprida, arreio. A carroça é nossa | `idle-loop`, `walk-loop`, `run-loop`, `alert` | | 1,35 m |

### C. Lacaios
| Nº | Quem | Por que o jogo precisa | Aparência essencial | Animações | Acerto | Peso |
|---|---|---|---|---|---|---|
| 17 | **Lacaio, 2 capas a mais** | Exército de 7 a 14 iguais fica repetido | Capa de junco mais rala, e outra remendada com linho. Mesmo corpo | as de hoje, mais `carry-loop` (parado, com peso nos ombros, para a laje da anta) | 0,63 s | 4.000 |
| 18 | **Lacaio de elite** | Hoje é o comum aumentado; precisa ser reconhecido no meio dos outros | Capa dupla até o cotovelo e roçadoura maior; o mesmo risco aceso | as de hoje | 0,63 s | 4.000 |
| 19 | **Lobo de osso** | Persegue quem foge e quem atira | Osso limpo cor de marfim, manta de junco no dorso, risco verde-água no crânio, boca fechada | as do lobo, mais `spawn` | 0,40 s | 2.500 |
| 20 | **Boi de osso** | Arromba tranqueira, segura beco | Chifre inteiro, canga partida ainda no pescoço, junco no dorso, risco no crânio | as 7, mais `spawn` | 0,80 s | 3.500 |

### D. Trocar os provisórios
Hoje são Estêvão e Constança com outra cor e tamanho. Cada um precisa ser gente de verdade, com nome, ofício e silhueta que se reconheça
de cima. Podem usar os corpos e as roupas de base dos camponeses. Todos: as 7 animações, até 5.000 triângulos.

| Nº | Quem | Por que o jogo precisa | Aparência essencial | Acerto | Tamanho | Além das 7 |
|---|---|---|---|---|---|---|
| 21 | **Capataz**, quem manda no grupo | O jogador precisa achá-lo primeiro | O mais alto; chapéu de aba e vara comprida, capa curta de couro | 0,60 s | 1,85 m | `order`: ergue a vara e aponta, 1,9 s |
| 22 | **Rezadeira**, chama os mortos pelo nome | Alvo urgente: solta um lacaio se ninguém a interrompe | Véu claro largo, mãos abertas, vela. Clara no meio dos escuros | 0,50 s, fraco | 1,60 m | `call-loop`: braços abertos; `call_end` |
| 23 | **Miliciano**, ex-soldado do concelho | O duro do grupo, não recua | Gibão acolchoado, gorro de ferro, chuço. Único com defesa de guerra, velha e gasta | 0,55 s | 1,78 m | |
| 24 | **Corredeira**, moça de recados | Dá a volta e vai no Venâncio | Magra, saia curta sobre calça, trança, faca de mato; inclinada para a frente | 0,40 s | 1,58 m | |
| 25 | **Ajudante**, aprendiz adulto | Inimigo fraco e numeroso | Magro, pá ou cajado, sem chapéu | 0,57 s | 1,68 m | |
| 26 | **Vizinha** | Fraca e numerosa, foge cedo | Avental, lenço, vassoura ou panela | 0,45 s | 1,58 m | |
| 27 | **A Caseira**, chefe do casal | Primeiro chefe para muita gente | Mulher de 60, larga, molho de chaves e cajado de zambujeiro | 0,60 s | 1,70 m | `call_group` 1,5 s |
| 28 | **O Almotacé**, fiscal da feira e chefe de Pedralva | Chefe da maior vila da fatia | Homem pesado, túnica vinho comprida, corrente, vara de medir com ponta de ferro | 0,65 s | 1,88 m | `order`, `call_group`, `attack_2` 1,0 s |

Ordem: 21, 22, 28, 27, 25, 26, 23, 24. Até chegarem, os provisórios continuam.

### E. Gente em rotina e eventos
| Nº | Quem | Por que o jogo precisa | Aparência essencial | Animações | Peso |
|---|---|---|---|---|---|
| 29 | **Aldeão e aldeã sem arma**, 2 modelos | Lavram, carregam, andam no enterro e na feira; ficam cinzentos na cidade tomada | Roupa simples, mãos livres; 3 cores feitas por nós | `idle-loop`, `walk-loop`, `run-loop`, `alert`, `work-loop` (enxada), `carry_walk-loop`, `hollow-loop` (parado, vazio) | 3.500 |

### E2. Lugares do campo (o jogo já funciona sem eles)
| Quem | Por que o jogo precisa | Aparência essencial | Animações |
|---|---|---|---|
| **Moleiro** | Vem quando se erra três vezes o compasso no moinho; hoje é um Cepo comum | Grande, avental branco de farinha, pau de moinho | as do Cepo |
| **Vigia cochilando** (animação a mais no Ajudante e no Cepo) | No arraial eles "dormem" de pé | Sentado, cabeça caída | `sleep-loop`, `sleep_to_alert` |

### F. Animais, segunda parte
| Nº | Quem | Por que o jogo precisa | Aparência essencial | Animações | Tamanho |
|---|---|---|---|---|---|
| 30 | **Urso pardo** | Chefe de campo e da gruta | Ombro alto, pelo escuro, focinho claro | as 7 (`attack` 0,75 s), `attack_2` de pé 1,10 s, `sleep-loop` | 1,05 m; 2 m de pé |
| 31 | **Corço** | Foge na direção contrária ao perigo; na terra tomada, para e olha | Fino, ruivo, mancha clara atrás | `idle-loop`, `walk-loop`, `run-loop`, `alert` | 0,70 m |
| 32 | **Raposa** | Leva a segredos | Cauda grande; canino em 60% | `idle-loop`, `walk-loop`, `run-loop`, `alert`, `sit-loop` | 0,38 m |
| 33 | **Garça-cinzenta** | Marca o vau | Pescoço em S, cinza | `idle-loop`, `walk-loop`, `takeoff`, `fly-loop` | 0,95 m |
| 34 | **Miúdos: perdiz, coelho, rã, pomba, galinha** | Vida barata em cada paisagem | Silhueta clara de cima; juntos numa textura | Nenhuma: 2 formas cada | 0,1 a 0,4 m |
| 35 | **Víbora** | Perigo pequeno que se aprende a ver | Zigue-zague no dorso | `idle-loop`, `alert` 1,0 s, `attack` 0,50 s | 0,6 m |
| 36 | **Cabra** | Variedade de rebanho; malha nova sobre a ovelha | Chifre para trás, barba | as da ovelha | 0,70 m |

### G. Mais tarde (fatia 4)
| Nº | Quem | Por quê |
|---|---|---|
| 37 | **Javali e urso de osso** | Últimas bestas do exército; esqueleto dos vivos |
| 38 | **Alcaide** (vila murada) e **Corregedor** (cidade) | Chefes das maiores conquistas; história a escrever |
| 39 | **Estêvão:** `attack_miss`, golpe que erra e não prende. **Estêvão e Constança:** `walk_back-loop` | Hoje o jogo disfarça os dois |

### H. Pedidos do Combate (animações a mais em quem já existe)
Detalhes e porquês em `combate.md`, seção 8.
- **Venâncio:** sequência de 3 golpes em arco (0,20, 0,20 e 0,35 s) e gesto de ordem com o braço (0,35 s). Vale fazer junto da versão leve.
- **Lacaio:** segundo golpe, diferente do primeiro (0,40 s).
- **Domingos:** golpe que erra (0,50 s) e chamado, batendo o martelo na tenaz (0,80 s).

### I. Versões leves para a luta cheia (poupam perto de 28 mil triângulos dos 230 mil)
Recebidas em 2026-12-30.
- **Lacaio do Ermo, versão de horda:** cerca de 1.500 triângulos (hoje 3.970, e são sete em cena: 28 mil). Mesmas quatro variantes, esqueleto e animações. Poupa 17 mil.
- **Venâncio, corpo e peito para a câmera do jogo:** corpo com 8.000 (hoje 16.250), peito 2.400 (4.860), cajado 1.900 (3.890). Poupa 11 a 12 mil. A redução automática da Godot fura o capuz com o forro (visto em foto): precisa de ser feita à mão, com o forro tirado onde não se vê.

### J. Pedidos da árvore livre
- **Ícone `ic_corrente`** (Corrente do livro, kit de ícones do Venâncio, 256 px como os outros): elos de luz violeta clara a saltar de uma pessoa a outra. Hoje o jogo usa o sinal do elo.
- **Venâncio, gesto da Corrente:** abrir o livro e apontar, 0,30 s até ao efeito. Hoje usa o gesto que já existe para as principais.

### K. Pedido opcional da Cisterna de Pedralva (`masmorras.md`, 9.4)
Sem pressa; nada espera por ele.
- **Egas (o Almotacé) e Domingos (o Cravo), gesto de pés presos:** `stuck-loop`, 1,0 s: os pés na água, puxa uma perna que não sai, com a arma na mão. Até lá usa-se o andar a metade da velocidade, com o sinal de descoberto que já existe.

## Como o jogo recebe
1. O item fica APROVADO lá, com `_leve.glb` e ficha. 2. O Diretor de jogos traz com a ferramenta do elenco. 3. O Combate ajusta vida, dano
e ritmo ao tempo de acerto **real**; o desejado é meta. 4. Marca-se `espera_modelo` como falso em `locais.json`, ou troca-se a base em
`rpg.json`.

**Conta da página:** hoje 40 MB, teto 50, e ainda entram os kits 2 e 3. A primeira leva soma cerca de 3,6 MB (dois camponeses 2,4;
lobo e cão 1,2), e o Venâncio leve deve devolver mais do que isso. Por isso ele não pode sair da leva.
