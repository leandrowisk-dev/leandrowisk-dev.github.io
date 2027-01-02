# Masmorras

**Em uma frase:** o jogador atravessa cinco salas e derruba um chefe para firmar o poder Lendário que escolheu, enquanto a regra da vez muda a maneira de atravessar.

Desenho de 2027-01-01. Construídos os passos 1 a 3 (da Cisterna, parte 9, os passos 1 a 6) e, no mesmo dia, o primeiro ajuste medido: onde há número com *(medido)*, é o do jogo. *(conta)* = calculado com os JSON de hoje; *(estimativa)* = palpite a medir; *(provado)* = visto no código. Onde choca com `builds.md` 4.3, `resistencia.md` 4.3 ou `locais.json` → `calabouco`, vale este.

## 1. Decisões

| Decisão | Porquê |
|---|---|
| A primeira é a **Galeria da Pedreira**, debaixo da Pedreira da Ponte (356, 125) | O lugar já está no mapa, com luz, pedra e a pedra que cai. Lugar novo mudaria o sorteio do vale, e o mato e os postos dos saves mudavam de sítio |
| Abre no **nível 6**, sem pedir cidade | Já decidido: vencer cidade não é obrigatório. É a primeira coisa grande fora das vilas |
| As salas são **um terreno à parte**, longe do vale | O vale dorme sozinho pela distância e sai da memória. O teto de desenhos fica só para as salas |
| A **dificuldade do mundo** manda, do Fácil ao Tormento 3. Não há degraus | A escada sem fim é a das Ondas. Duas escadas com o mesmo papel, corta-se uma |
| Prêmio só daqui: **firmar um poder**, à escolha | É o que as Ondas não dão: lá o número do poder sai à sorte |
| Cair repete **só a sala**. Sem chave, sem relógio de dia, sem limite de quedas | Regra do usuário. O que se perde é o tempo da sala |
| Gente, chefe, peças e sons de hoje | A variedade vem do objetivo, da ordem e da regra |

**Do Diablo 4, o que fica** (lido por resumo de busca): os objetivos estão no caminho, sem voltar atrás ([mudanças depois do teste aberto](https://news.blizzard.com/en-us/article/23938289/diablo-iv-open-beta-retrospective-transforming-feedback-into-change)); os últimos de pé vêm ter com o jogador (a mesma página); cada entrada tem lado bom e lado mau. **Fica de fora:** a chave gasta.

## 2. Ciclo e lugar no jogo

A cada 10 s: limpar um grupo, ver por onde entra o seguinte, usar a sala a favor. Por partida, 7 a 8 min: quatro salas, o chefe, o baú, um poder mais firme. Entre partidas: três vitórias fecham uma Lendária certa.

**Por que ir aqui em vez das Ondas:**

| | Ondas | Masmorra |
|---|---|---|
| Serve para | Subir de nível, abrir Tormentos, Lendária nova à sorte | Acabar a build: o poder certo no número certo |
| Experiência por minuto, Normal, com telas *(conta)* | Perto de 300 | 224 (o campo dá 144) |
| Lendária certa | 1 por partida, se juntar 60 Brasas | 1 na primeira vitória e a cada 3 (uns 25 min), do lado do corpo que o chefe dá |
| **Só ali** | Degraus | **Firmar**, e saber antes se a Lendária é de ataque ou de defesa |
| Ao cair | Metade das Brasas | Repete a sala |

**Sem castigo por escolher:** nenhuma dá tudo. Sem Ondas não há Tormento; sem masmorra a build fica com números ao acaso.

## 3. Regras

### Entrar, cair, sair
- **Entrar:** tocar na boca da galeria, ou **Jogar** em Missões e no Mapa, de qualquer lugar sem luta (o mesmo caminho de `jogar_ondas`). Não entra em luta, com baú das Ondas por abrir, nem com evento em cima da Pedreira.
- **A entrada mostra:** dificuldade ligada, regra da vez, chefe, o que ele dá e quantas vitórias faltam para a Lendária. Um botão: **Jogar**.
- **O exército entra inteiro**, como nas Ondas. Classe sem lacaios não perde nada: nenhum objetivo pede lacaio nem corpo.
- **Porta:** abre quando o objetivo acaba. Cada sala vencida dá **1 poção**; a última passagem enche vida, recurso e poções.
- **Vagas:** cada sala tem uma fila de grupos que entram pelas bocas quando sobram 15 ou menos de pé. É assim que a partida cresce: mais gente a chegar, não gente mais dura.
- **Lá dentro atacam-no até 6 ao mesmo tempo a mais** do que no vale *(medido: sem isto ninguém caía em 28 partidas)*; do Tormento 2 em diante são 3, porque o Tormento já traz os seus.
- **Começar da porta:** quem lhes atira ainda na passagem começa a sala. Antes o chefe morria à porta, sem pedra nem ajudantes.
- **Últimos de pé:** com 5 ou menos e ninguém por entrar, os que restam vêm ter com ele.
- **Cair:** volta à porta da sala em menos de 2 s, inteiro, com os lacaios que tinha ao entrar nela. A sala recomeça do zero; as vencidas continuam vencidas. Não tira experiência, peça nem prêmio, e não conta para baixar a dificuldade.
- **Três quedas na mesma sala:** o jogo oferece, uma vez, seguir sem a regra da vez. O prêmio é o mesmo.
- **Sem lucro em cair:** cada sala paga a experiência de cada pessoa uma vez. Repetida, paga só quem não tinha caído.
- **Sair** (na pausa; o botão do mapa abre-a lá dentro): guarda a sala e quem já pagou, e fica com a experiência e as peças que apanhou; não abre o baú.
- **Fechar o jogo:** ao abrir, está na Pedreira, e a entrada diz **Continuar na sala 3**. Não expira. Baú por abrir fica à espera.
- **Lá dentro** não há eventos, mato, viagem nem troca de dificuldade.

### A conta da força
- Força das salas = 1 + cidades vencidas, **de 1 a 3** (3 é a das Ondas). Abaixo de 2, Arqueira, Miliciano, Corredeira e Rezadeira dão lugar a outros pela `troca` de `horda.json`: já funciona *(provado)*.
- Vida, dano, teto do golpe, Poder e raridade saem da linha de `dificuldade.json`. Nada multiplica por cima: uma fórmula só.
- **Gente:** os grupos crescem com `gente_no_campo`, com o prêmio repartido. Em cena até 24, em todas as dificuldades; nunca acima do teto do aparelho.

### A regra da vez
Na primeira visita não há nenhuma. Depois sai uma à sorte, nunca a mesma duas vezes seguidas; no Tormento 3, **duas**. Valem da primeira sala ao chefe.

| id | Nome | Aperta | Ajuda |
|---|---|---|---|
| `pedra_solta` | Pedra solta | A cada 5 s cai uma pedra onde ele está: aviso de 1,2 s, raio de 1,8 m | A pedra fere também os outros: atraída para um grupo, limpa-o |
| `gente_de_mando` | Gente de mando | Mais uma elite em cada sala, e todas de um poder | Cada elite larga uma peça Mágica ou melhor e devolve uma poção |
| `pressa` | Pressa | Eles andam 15% mais depressa | As poções voltam duas vezes mais depressa |

**Porquê estas três:** mudam onde se pisa, quem se mata primeiro e quando se bebe. Nenhuma olha para a build, e as peças já existem (`atividade_pedreira.gd`, `elites.gd`, `pocao_volta_vezes`). Regra nova = uma linha de dados.

### Prêmio

| O quê | Quanto | Porquê |
|---|---|---|
| **Firmar um poder** | **+10** pontos no Fácil e Normal, **15** no Difícil e T1, **20** no T2, **25** no T3 | O Tormento maior rende mais, e todos chegam ao mesmo fim |
| **Lendária, 1 de 3** | Na primeira vitória e depois a cada 3 | Cerca de 2,4 por hora *(conta)*; as Ondas dão perto de 3,5 |
| Peças | 1 Rara, no Poder da dificuldade | Uma certa por partida |
| Ouro e Ferro | Ouro de 2 eventos, 8 Ferro | Menos do que os baús das Ondas (3 eventos ou 12) |
| Experiência | Comuns a 27%, porque são o dobro; elite e chefe inteiros; baú com 200 × força × dificuldade | Comum não larga ouro nem peça, como nas Ondas: muita gente não enche a bolsa |

- **Firmar:** a força de um poder é um sorteio de 0 a 100 entre o pior e o melhor número (Estouro em cadeia: 30 a 45%). Ele escolhe um poder que **veste** ou que está **no Livro**, e ele sobe na peça e no Livro. Para aos 100. Não paga ouro nem volta a gravar.
- **Casos de borda:** sem nenhum poder, ou tocando em **Guardar**, os pontos juntam-se para a próxima. Peça e Livro com forças diferentes: conta o maior, e os dois ficam iguais. O que passa de 100 volta à reserva. Com tudo a 100, dá 12 Ferro.
- **Quanto dura** *(conta)*: de 50 a 100 são 5 vitórias no Normal e 2 no T3. Os seis poderes vestidos pedem 15 a 20 vitórias nos T1 e T2, umas 2 h a 2 h 30. Os 23 pedem perto de 60.
- **Não quebra o teto** *(simulado, necromante, `livre.py 20 30`, todos os poderes a 100 contra o meio de hoje)*: pior combinação **149,5%** no nível 20 (hoje 149,3%) e **146%** no 30; o limite é 150%. Folga curta: poder novo no livro obriga a repetir. As outras cinco classes simulam-se quando tiverem poderes.
- **O chefe diz o lado:** Domingos ferra, por isso dá só peças de **ataque** (arma, cabeça, braços). O lado existe em todas as classes (`vai_em` em `poderes.json`).

### Missões, Mapa e save
- **Antes de tomar o vale**, do nível 6 em diante: a fortaleza, **a masmorra**, o que o herói tem por crescer. Evento e lugar passam a primeira reserva.
- **Com o vale tomado:** o degrau, **a masmorra**, o poder que falta. A folha do Tormento passa a primeira reserva: a do degrau já diz que Tormento ele abre.
- **A folha:** "Vencer a Galeria da Pedreira: 1 Lendária, à escolha entre 3"; depois "Faltam 2 vitórias para a Lendária certa", com a barra de 3. Cumpre-se pela contagem de vitórias e nunca acaba.
- **Livro cheio:** "Melhorar o poder…" passa a levar à masmorra, que é onde se melhora sem sorte.
- **Mapa:** a marca da Pedreira ganha a laje de masmorra (`interface/guia.md`), e o cartão ganha **Jogar**.
- **Save 14**, só acrescenta, no herói: `masmorras` = `{vitorias: {galeria: 0}, firmeza: 0, ultima_regra: "", partida: {}}`; `partida` = `{qual, semente, regras, sala, quedas, bau}`, gravada a cada porta e apagada depois de o baú entrar.

## 4. FATIA 1: a Galeria da Pedreira

Completa: entrada, quatro salas, elite a meio, chefe, baú, três regras, metas e save.

### Planta
Terreno de **32 × 124 m**, com origem 220 m a leste do vale. Vê-se de cima, com a câmera de hoje; sem teto. Passagens de 4 × 6 m. Todas as salas do meio têm a **mesma medida e as mesmas portas**, e por isso trocam de ordem.

| Troço | Avanço, m | Largura × fundo | Porta sul / norte (x) |
|---|---|---|---|
| Sala 1, Boca da Galeria | 4 a 20 | 24 × 16 | 0 / +6 |
| Lugar 2 | 26 a 44 | 24 × 18 | +6 / −6 |
| Lugar 3, com a elite | 50 a 68 | 24 × 18 | −6 / +6 |
| Lugar 4 | 74 a 92 | 24 × 18 | +6 / −6 |
| Sala 5, Forja do Cravo | 98 a 120 | 24 × 22 | −6 / sem saída |

- Cada sala atravessa-se em diagonal, para a frente e nunca para trás. A partida pode sair **espelhada**.
- **Duas bocas** por sala do meio, e duas na do chefe, nas paredes leste e oeste, a 9 m da parede sul: túneis escuros de 2,4 m, por onde entra quem falta. Ninguém aparece no meio do chão.
- Parede do lado da câmera com 0,6 m, as outras com 2,4 m. Livre de obstáculos: ao menos 70% do chão, e sempre 3 m à volta das portas e das bocas.
- **Variação:** 6 ordens × 2 lados × 3 regras = **36 partidas** diferentes, mais as listas A e B de gente. Nunca a mesma ordem duas vezes seguidas.

### Peças (só as de `casario_novo.gd`, `casario.gd` e `casario_do_campo.gd`)
Posições em metros a partir do meio da parede sul da sala.

| Sala | Peças |
|---|---|
| Boca da Galeria | `degrau` e `esteio` nas paredes; `cabrea` (−8, 11); `bloco` (−3, 6) e (5, 10); `barril` e `caixote` (9, 4) |
| Paiol | Três montes de `lancas`, `caixote` e `estandarte`: (−7, 12), (0, 8), (7, 13); `lenha` e `saco` nos cantos |
| Três Velas | Três `vela` acesas: (−9, 5), (9, 8), (−8, 14); três bases de `esteio` junto da porta norte; `tenda` (8, 14) |
| Poço | `muro_baixo` em roda de raio 2 m no meio (0, 9), que corta o caminho de quem ataca; `bloco` nos quatro cantos |
| Forja do Cravo | `fogueira` (0, 18); quatro `esteio` em (±6, 7) e (±6, 15); `lancas` e `lasca` nas paredes |

Chão `cascalho` e `laje`, paredes de `rocha` e `cantaria` (`relevo.gd`), com paleta própria por sala (`galeria_<id>`). O segundo bloco da Boca é hoje uma `zorra` nos carris, e um caixote da Forja uma `bigorna`, com as mesmas medidas. **Por cima disto** vai o que não trava ninguém (`TracoDaGaleria`): escoras, tochas, ferramentas e um traço por sala. Carris e luz do dia na Boca; lanças nas paredes do Paiol; nichos de velas nas Três Velas; água, musgo e luz fria no Poço; fornalha acesa na Forja. **Imagem nova: nenhuma.**

### Objetivos e grupos
Receitas de `horda.json`, com gente de `rpg.json`; o número é o tamanho do grupo no Normal. Quem dorme acorda a 9 m. Arqueiras de pé: no máximo 2.

| Sala | O que se faz | Lista A | Lista B |
|---|---|---|---|
| **1 Boca da Galeria** | **Limpar.** Três grupos dormem; quatro vagas entram pela porta norte | `feira` 12, `ceifa` 10, `feira` 12; vagas `milicia`, `carroca`, `romaria`, `milicia`, de 12 | `ceifa` 11, `feira` 12, `ceifa` 11; vagas `romaria`, `milicia`, `carroca`, `milicia` |
| **Paiol** | **Quebrar** os 3 montes de armas. Cada um de pé chama 3 a cada 10 s, **18 no total** | `milicia` 12, `carroca` 10, `feira` 12; cinco vagas de 12; chegam `corrida` | `romaria` 12, `milicia` 12, `feira` 10; cinco vagas; chegam `corrida` |
| **Três Velas** | **Levar** cada vela à sua base. Pegar numa acorda um grupo, e outro segue-o | `romaria` 12; velas: `matilha` 9, `feira` 12, `ceifa` 11; seguem `milicia`, `carroca`, `milicia` | `feira` 12; velas: `milicia` 11, `matilha` 9, `romaria` 12; seguem `romaria`, `milicia`, `carroca` |
| **Poço** | **Sobreviver 100 s.** As portas fecham; 8 a cada 2 s, por uma boca de cada vez; 130 pagam experiência | `milicia` e `carroca` à vez | `feira` e `romaria` à vez |
| **5 Forja do Cravo** | **Domingos** (`domingos`) | `milicia` 12 | `carroca` 10 |

- **Monte de armas:** vida **150 × vida da dificuldade**, a da paliçada de Vilar. Parte-se com golpe, habilidade ou lacaio. Com os três no chão, a sala acaba quando caem os que já entraram.
- **Vela:** pega-se e pousa-se ao passar por cima, sem botão. Vai uma de cada vez, a flutuar atrás dele: **nenhuma classe precisa de gesto novo**, e luta-se à mesma. Não cai nem se apaga.
- **Poço:** se todos caírem, entra logo o grupo seguinte. Aos 100 s param de entrar e os de pé fogem, como nas Ondas.
- **Elites:** uma em cada lugar do meio (2, 3 e 4; do Tormento 2 em diante só 3 e 4), no segundo grupo da sala (no Poço, aos 20 s). Nenhuma na Boca nem na Forja: com uma na Forja, todas as quedas eram lá, e no lugar 2 fazia 20 das 28 quedas dos Tormentos 2 e 3 *(medido)*. `trazer_elite` com 1 poder, sempre.
- **Chefe:** vida × 6,5 (4,8 / 4,6 / 4,0 nos Tormentos 1 a 3, onde a vida de todos já sobe e ele durava 83 a 94 s; nas Ondas é 2) e os golpes de hoje. Com 2,4 caía em 11 a 41 s. Chama 6 `corrida` pelas bocas aos 66% e aos 33%. **Só aqui:** a cada 6 s cai uma pedra onde o jogador está, com aviso de 1,2 s. Se apanhar Domingos, ele fica **descoberto 3 s** e leva o dobro, no máximo uma vez a cada 10 s. Qualquer classe o faz só com os pés. Com `pedra_solta`, cai a cada 4 s, e não há duas contagens.
- **Reação:** o primeiro golpe de Domingos acerta a 0,40 s de animação; com o ritmo 0,9 e a pausa de 0,25 s, dá **0,69 s** *(conta)*. Pancada que pese mais de 25% da vida avisa no chão, como hoje.

### A conta de uma partida *(medido no Normal, nível 10, força 3, lista A, sem regra)*

| Sala | Gente | Tempo do piloto |
|---|---|---|
| 1 Boca | 82 | 33 a 56 s |
| Paiol | 118 | 77 a 106 s |
| Três Velas | 80 | 71 a 109 s |
| Poço | 130 pagam | 100 s |
| Forja | 25 | 38 a 60 s |
| **Total, com passagens** | | **6 a 7 min e meio**, perto de 1.600 de experiência |

- **De onde vem o tempo:** de vagas, nunca de vida nos comuns. No nível 6 são perto de 7 min; nos Tormentos, 8 a 10.
- **Para matar Domingos:** 330 × 6,5 × 1,51 = **3.240 de vida**. Alvo: 40 a 70 s, com três a cinco pedras acertadas.
- **Para morrer:** um golpe não passa de 45% da vida prevista (50% no Tormento): da vida cheia são precisos **três** no Normal, **dois** no Tormento, sem peças nem poção.
- **Laços com limite:** 18 chamados no Paiol, 130 pagos no Poço, 12 chamados na Forja, pedra a cada 4 s no mínimo.

### Peso

| Teto | Hoje | Masmorra |
|---|---|---|
| Página 49 MB | 48,5 | **Menos de 0,1 MB** *(estimativa)*: regras, textos e dados. A entrada e o baú usam a mesa das Missões e os cartões de `escolha.gd`; sons e música são os que há. Se passar de 48,7, procura-se o erro, não se pede mais teto |
| 150 desenhos | Ondas com 40: 80 a 87 | Até 110 |
| 250 mil triângulos com 40 vivos | 146 a 167 mil | Até 170 mil; prova-se também com 40, mesmo usando 24 a 32 |
| Vídeo 155 MB | Ondas: 130 a 138; pior luta 152 | Até 140. Os blocos do vale saem antes de entrarem os da galeria: **nunca os dois juntos** |

Conteúdo e números nascem em `livro/dados/comum/jogo/masmorras.json` e copiam-se para `projeto/dados/`. `lugares/masmorra.gd` herda de `Atividade`, como as Ondas.

### Ordem de construção
1. **O terreno à parte, só com a sala 1.** Entrar, limpar, cair, sair, voltar ao vale. Prova o maior risco antes do resto.
2. **As outras três salas**, com bocas e portas, em ordem fixa. Mede-se o tempo.
3. **Domingos, a pedra e o baú com Firmar.** Já se joga inteira: **o usuário joga aqui**.
4. **Ordem, lado, listas A e B e as três regras.**
5. **Missões, Mapa, save 14, Tormentos e peso.**

### Está pronta quando
Os que têm número confirmam-se com o piloto: quatro árvores, duas partidas por árvore e dificuldade.

1. Da porta ao baú, o piloto leva **6 a 10 min** no nível 6 Normal, no 10 Normal, no 14 T1 e no 26 T3.
2. Acaba **ao menos 7 de cada 8** partidas; entre 10% e 40% têm ao menos uma queda, e quase todas acabam com até 3; nenhuma sala faz mais de metade das quedas.
3. As 36 combinações e as duas listas acabam: nenhuma porta fica fechada, ninguém preso, ninguém a nascer na parede ou noutra sala. Com teto de 40, 24 e 14.
4. A **classe de prova** (sem lacaios nem corpos, **usando habilidades**) acaba as cinco salas. *Mudou em 2027-01-01, por decisão do Diretor:* antes dizia "só golpe". Nenhuma classe joga sem habilidades, e só com o golpe o piloto não passa da sala 2 nem do vale; o critério servia para provar que nada pede lacaio nem corpo, e é isso que fica.
5. Cair devolve o controle em menos de 2 s na porta da sala, sem perder experiência, peça nem sala vencida; cair de propósito dez vezes não dá mais experiência.
6. Fechar o jogo em cada sala e com o baú por abrir, e reabrir: continua onde estava e paga **uma vez só**.
7. Firmar sobe peça e Livro o que a tela diz, para nos 100 e guarda o que sobra; `livre.py 20 30` com tudo a 100 fica até 150%.
8. Depois de sair, o vale está igual: mesma `assinatura()`, mesmas cidades, posto e lugares. Os saves 2 a 13 abrem sem perder nada.
9. Página até 49 MB, até 150 desenhos, 250 mil triângulos com 40 vivos, 155 MB de vídeo, nenhum programa montado na luta, e a memória do vale volta ao que era ao fim de cinco entradas e saídas.
10. Missões mostra a masmorra do nível 6 em diante, com qualquer save, e nunca fica vazia.
11. **O que manda:** o usuário joga três seguidas por vontade. Se não jogar, mexe-se nas salas, não no prêmio.

## 5. Depois desta

Cada uma com o mesmo motor, **um objetivo novo** e outro chefe, para cada uma ser a resposta a uma pergunta diferente.

| Ordem | Masmorra | Objetivo novo | Chefe e o que dá |
|---|---|---|---|
| 2 | **Adegas de Vilar**: desenho completo na parte 7 | Apanhar quem corre com a chave; esvaziar os tonéis | Estêvão e Constança (`estevao`): peças de **defesa** |
| 3 | **Celeiro do Casal**: desenho completo na parte 8 | Abrir caminho entre fardos a arder | A Caseira: Lendária de um **encaixe** à escolha |
| 4 | **Cisterna de Pedralva**: desenho completo na parte 9 | Abrir três comportas; apagar três braseiros; a água nunca some, só muda de lado | Almotacé e Cravo (`almotace`): um **poder que falta**, à escolha entre 3 |

A segunda começa quando os critérios 1 a 10 passarem; o 11 não trava ninguém, só diz o que corrigir. Com duas abertas, a folha de Missões mostra a que tem a Lendária mais perto; empatadas, a que ele não fez por último.

**Pedido opcional ao Estúdio de Personagens, sem pressa:** um chefe próprio de galeria, mineiro adulto, com golpe de picareta no chão. Nada espera por ele.

## 6. Riscos

| Risco | Como se vê | O que se faz |
|---|---|---|
| **O terreno à parte.** A `Jornada` tem uma região e um terreno só, e o herói, os lacaios e a Besta guardam o terreno em que nasceram *(provado)* | Passo 1: gente a atravessar paredes, ou o vale a acordar | Trocar terreno, blocos e minimapa num só lugar, com o ecrã escuro, e dizê-lo a quem já vive. `TerrenoMundo` passa a aceitar uma origem |
| **Quem falta entra a 12,5 m dele.** Numa sala isso cai na parede, e o grupo fica à espera para sempre, ou noutra sala *(provado: `Bando._entrar_em_onda`)* | Critério 3 | Entrar sempre pelas bocas, com `Bando.emboscar`, que já recebe uma lista de portas |
| Sete minutos é estimativa | Critério 1 | Mexer no número de grupos, nunca na vida deles |
| Parede e gente a tapar o herói numa tela pequena | Fotos de cada sala com 24 e 40 | Baixar a parede sul; tirar peças do meio |
| Firmar deixa a caça à sorte sem graça | O usuário deixa de ligar a Lendárias novas | Baixar os pontos por vitória, não o teto |

## 7. A SEGUNDA: Adegas de Vilar

**Em uma frase:** na Galeria ele aguenta o que lhe cai em cima; nas Adegas ele empurra pipas contra os outros e foge das que vêm a rolar.

**Construída em 2027-01-02, os sete passos; falta o usuário jogar.** O que saiu diferente do desenho, e o que se mediu, está em **7.12**, que manda sobre o resto desta parte. *(medido)* = número da Galeria; *(conta)* = tirado dela ou dos JSON; *(estimativa)* = palpite a medir. O que aqui não se diz é igual à Galeria (partes 3 e 4): entrar, cair, sair, últimos de pé, experiência, poções, regra da vez, Firmar.

### 7.1 O que muda

| | Galeria | Adegas |
|---|---|---|
| O lugar | Cai pedra só no chefe | **Pipas** em todas as salas: empurram-se, rolam e rebentam |
| Como se luta | Ficar e aguentar | Escolher o lado de onde se bate; atravessar a faixa na hora certa |
| Objetivos novos | – | **Esvaziar** (guardar um sítio) e **apanhar** (cortar o caminho a quem corre) |
| Chefe | Um, com pedra | **Uma dupla**, com pipa |
| Dá | Arma, cabeça, braços | **Peito, pernas, pés** |

**Ficou de fora:** o escuro com candeias. No celular taparia os avisos no chão, e duas novidades de lugar ao mesmo tempo são demais. Corredores estreitos só numa sala, e nunca abaixo de 4 m.

**Onde e quando**
- **Boca:** na **Carvoaria do Cepo** (312, 26), debaixo dos fornos do próprio Estêvão: `lugar: "carvoaria_do_cepo"`, `c: [5.2, -6.3]`, `giro: 0.12`. O sítio já existe e está livre entre os fornos e o toco *(conta)*. Lugar novo mudaria o sorteio do vale.
- **Nível 8**, sem pedir cidade nem a Galeria. Força, 1 + cidades, de 1 a 3, como lá.
- Apertar Aquecer no forno e entrar nas Adegas são sítios a 5 m um do outro: os botões não se cruzam. Com o forno a aquecer, não se entra.
- **Não é** o caso das adegas de `resistencia.md` 4.4: esse pede a Guiomar e fica como está. Aqui nada se encomenda ao outro estúdio.

### 7.2 A pipa

Uma regra, duas maneiras de a ver. Vale em todas as salas.

| | Pipa parada | Pipa solta |
|---|---|---|
| Onde | Nos sítios marcados `O` | Sai de uma boca e vai até à outra, pela faixa do meio |
| Quem a põe a andar | **Ele, andando contra ela 0,25 s**, ou com um golpe ou habilidade que a apanhe | A sala, de tantos em tantos segundos, ora de um lado, ora do outro |
| Aviso | Treme 0,25 s | Faixa no chão **1,2 s** antes |
| Caminho | Em linha reta, para longe dele, até 10 m | Os 24 m da sala |
| Velocidade | 7 m/s | 8 m/s |
| Fere | **Só os outros.** Ele e os dele nunca | **Todos**, uma vez cada |
| Acaba | Rebenta em parede, peça, tonel ou outra pipa. Não volta | Some na boca do outro lado |

- **O que faz a quem apanha:** 40 de dano × a força, o da pedra; empurra 1 m para o lado e faz tropeçar. Elite e chefe não tropeçam nem são empurrados.
- **Ao rebentar:** vinho num raio de 2,5 m, 5 s: os inimigos lá dentro andam devagar (o estado `lentidao` que já existe). A ele não faz nada.
- **Nele**, a solta dá 26 × a força, e num lacaio 30, como a pedra. Da vida cheia nunca mata.
- **Parada, fecha o chão** como um monte de armas; a rolar e rebentada, não.
- **A solta espera** se alguém ainda está a entrar por uma boca, e não há segunda enquanto a primeira rola. Só corre com luta na sala.
- **Lacaio não toca em pipa parada.** Senão gastava-as todas antes de o jogador chegar.
- **Os tiros** passam por cima da que rola; na parada, contam como golpe.

**Para as seis classes:** empurrar é andar, e fugir é andar. Nenhum objetivo pede lacaio, corpo, tiro ou golpe de perto.

### 7.3 As salas

Mesmo terreno da Galeria: 32 × 124 m, as mesmas portas, bocas, passagens, 6 ordens, 2 lados e listas A e B. Conferido por conta em todas: há caminho da porta a cada grupo, boca e porta; portas e bocas livres; obstáculos até 7% do chão.

Plantas: 1 letra = 1 m, norte em cima, câmera do sul. `O` pipa parada, `T` tonel, `E` estante de pipas (1,1 m de altura, não tapa ninguém), `1 2 3` grupo que dorme, `k` ponto de quem corre, `X` chefe, `-` faixa da pipa solta, `< >` bocas, `b c i s l` barril, caixote, esteio, saco, lenha.

**A curva:** empurrar sem risco (sala 1); as três do meio trocam de ordem, e cada uma junta uma coisa só; no chefe, tudo. Como a Ladeira pode sair depois ou antes das outras, a faixa explica-se sozinha: a primeira pipa solta da partida vem com **2 s** de aviso e quando ele ainda está perto da porta sul.

**Sala 1, Rampa das Pipas (limpar) e lugar do meio, Os Três Tonéis (esvaziar)**
```text
                              #####    #################
                              #...i....i..EEEEEE.......#
#################    #####    #b..........EEEEEE.......#
#...............i....i...#    #........................#
#EE....................EE#    #...................TT...#
#EE....................EE#    #...................TT...#
#EE.........3..........EE#    #........................#
#EE....................EE#    #............1...........#
#........................#    <................O.......>
#..............O.........#    <.......O................>
#.....1.............2....#    <........................>
#........................#    #........................#
#........................#    #...........TT...........#
#........................#    #...........TT...........#
#........O......O........#    #...TT...................#
#........................#    #...TT...................#
#........................#    #........................#
#.b....................c.#    #.......................b#
#..b.....................#    #......................s.#
###########    ###########    #################    #####
```
**Lugares do meio: Corredor das Chaves (apanhar) e Ladeira (limpar com pipa solta)**
```text
#################    #####    #####    #################
#b.......................#    #llli....i...............#
#........................#    #lll.....................#
#..k.........k........k..#    #........................#
#........2...............#    #............2.......3...#
#...............O........#    #........................#
#....EEEEEE....EEEEEE....#    #........................#
#....EEEEEE....EEEEEE....#    #........................#
<........................>    <------------------------>
<.................1......>    <------------------------>
<........................>    <------------------------>
#........................#    #........................#
#....EEEEEE....EEEEEE....#    #........................#
#....EEEEEE....EEEEEE....#    #........................#
#.........O..............#    #......1.................#
#........................#    #........................#
#..k.........k........k..#    #........................#
#........................#    #.......................c#
#.......................b#    #b.......................#
#####    #################    #################    #####
```
**Sala 5, Adega do Cepo**
```text
##########################
#.b......EEEEEEEE......c.#
#.b......EEEEEEEE......b.#
#........................#
#........................#
#........................#
#....O..............O....#
#........................#
#i...........X..........i#
#........................#
#........................#
#........................#
<------------------------>
<------------------------>
<------------------------>
#........................#
#........................#
#.....O.............O....#
#........................#
#........................#
#........................#
#........................#
#........................#
#####    #################
```

| Sala | Ensina | Tensão | Respiro | Dura *(conta)* |
|---|---|---|---|---|
| **Rampa das Pipas** | Da porta, as duas primeiras pipas apontam aos dois grupos que dormem: empurrar uma abre a luta a favor | As duas últimas vagas | Até empurrar, nada acorda | 35 a 55 s |
| **Os Três Tonéis** | Guardar um sítio | O segundo grupo entra a meio do tonel | O caminho até ao tonel seguinte | 75 a 100 s |
| **Corredor das Chaves** | Cortar caminho pelo vão do meio | O grupo que vem com a chave | Depois de a apanhar | 75 a 105 s |
| **Ladeira** | Atravessar na hora certa, e pôr os outros na faixa | Duas vagas seguidas com pipa | Os lados da sala, fora da faixa | 75 a 100 s |
| **Adega do Cepo** | Nada de novo | Aos 50% de vida do Cepo | A última passagem enche tudo | 40 a 70 s |

**Os Três Tonéis.** Ficar a menos de **3,5 m** de um tonel esvazia-o em **16 s**, com a barra de `Eventos.andamento`.
- Qualquer ordem. Sair pausa; nada se perde e não há limite de tempo.
- Ao começar cada tonel entra um grupo; aos 8 s dele, outro. Se já há mais de 15 de pé, o grupo espera na `fila`, como as vagas.
- Não conta com ele caído. Lacaio não esvazia.
- Com os três secos, a sala acaba quando cair quem entrou.

**Corredor das Chaves.** Três chaves, uma de cada vez. Quem a leva é uma **Vizinha**, com um feixe de luz por cima.
- Entra por uma boca com o seu grupo e corre entre os seis pontos `k`, em roda, a **2,4 m/s** (ele anda a 3). Escolhe sempre o vizinho mais longe dele e descansa **1,2 s** em cada ponto. Não ataca.
- **55 de vida × a da dificuldade**: uns dois golpes, para não cair com um tiro ao acaso. Tropeça, levanta-se e continua.
- Caindo, a chave conta logo: não se apanha do chão. Aí entra o grupo que segue, e a chave seguinte vem quando sobram 15 ou menos.
- **Nunca fica presa no jogo do gato:** aos 8 s cansa-se: anda a metade e descansa 4 s em cada ponto. Se não avança em 3 s, escolhe outro ponto.
- Paga a experiência de uma Vizinha. Não conta para "últimos de pé": quem corre não vem ter com ele.

**Ladeira.** Limpar, com uma pipa solta a cada **8 s**. Os grupos que dormem estão fora da faixa.

**Elites:** uma por lugar do meio, no segundo grupo da sala; do Tormento 2 em diante, só nos lugares 3 e 4 *(medido na Galeria)*.

### 7.4 O chefe: o Cepo e a Restolha

Estêvão (`estevao`) e Constança (`constanca`), com a guarda. Golpes, corrida e par são os de hoje, das Ondas e de Vilar; **nenhum gesto novo**.

- **O truque:** uma pipa que apanhe Estêvão, solta ou empurrada, deixa-o **descoberto 7 s** (eram 3), a levar o dobro, no máximo uma vez a cada 10 s. É o `expor` do Cravo.
- **A solta** sai a cada **7 s**. Chegar à faixa, esperar o aviso e dar dois passos: ele vem atrás a 2,15 m/s e fica nela. Há ainda quatro paradas para quem preferir empurrar.
- **Quem luta de longe** tem a corrida dele: ao fim de 4 s sozinho, ele corre até 10 m em linha reta. Ficar do outro lado da faixa trá-lo para ela.
- **Constança** corre à volta e morre cedo. Caindo um, o outro bate mais seguido (`ao_cair_um`, já existe): a escolha de quem cai primeiro é do jogador.
- **Aos 50% de Estêvão** entram 8 `corrida` pelas bocas, uma vez.
- **Acaba** com os dois e a guarda no chão. Se Constança for a última, a seta aponta para ela.
- Com `pedra_solta`, a pedra cai como nas outras salas, a cada 5 s, e não o abre. Ela não avisa enquanto uma pipa avisa ou rola.

**Vida** *(conta, nível 10, força 3)*: Estêvão 60 × 6 × 5,0 × 1,51 = 2.720; Constança 30 × 3 × 5,0 × 1,51 = 680. Juntos **3.400**, contra 3.240 de Domingos, que durou 38 a 60 s. Nos Tormentos 1 a 3, 3,7 / 3,5 / 3,1, a mesma descida que ele precisou. **Alvo: 40 a 70 s**, com três ou quatro pipas. O relógio conta até Estêvão cair.

### 7.5 Números de partida

| Sala | Gente | Galeria, para comparar *(medido)* |
|---|---|---|
| Rampa | 82 | 82 em 33 a 56 s |
| Tonéis | 84, e 48 s parados no mínimo | Velas: 80 em 71 a 109 s |
| Chaves | 97, três delas a correr | Velas: 80 em 71 a 109 s |
| Ladeira | 106 | Paiol: 118 em 77 a 106 s |
| Adega | 22 | 25 em 38 a 60 s |
| **Total** | **391** | 435 |

- **Tempo** *(conta)*: 5 min a 7 min 10 s de luta, mais 20 a 30 s de passagens. No nível 10 deve ficar entre 6 e 7 min e meio. Se sair abaixo de 6, mais uma vaga na Ladeira e uma na Rampa.
- **Experiência** *(conta)*: perto de 1.450, contra 1.600. Por minuto fica igual: nenhuma é a melhor para subir de nível.
- **Laços com limite:** seis grupos nos Tonéis, seis nas Chaves, três chaves, 8 chamados no chefe, pipa a cada 7 s no mínimo.

**Os dois erros da Galeria, tratados à partida:**

| Erro | O que se faz já | Se voltar |
|---|---|---|
| **A sala 2 juntou as quedas** nos Tormentos | Sem elite no lugar 2 do Tormento 2 em diante | Uma vaga a menos no lugar 2, seja qual for a sala. Não mexer na sala em si: ela troca de lugar |
| **Tormentos 2 e 3 mais duros que o pedido** | Começa-se **abaixo**: 28 em cena e não 32; elite com **um** poder e não dois; 3 atacantes a mais, como lá | Primeiro menos gente em cena, depois vida do chefe. Nunca vida dos comuns |

Sobe-se depois de medir, se menos de 10% das partidas tiverem queda.

### 7.6 Prêmio, e porque se alterna

- **Firmar** dá os mesmos pontos, **em qualquer poder** e na mesma reserva. A última coisa a fazer era obrigar a uma delas.
- **Lendária, 1 de 3:** na primeira vitória **daqui** e a cada 3 **daqui**, só de **peito, pernas e pés** (`lado: "pano"`, que `Premios.do_lado` já lê).
- **A peça Rara** passa a sair do lado do chefe, **nas duas** masmorras: cada visita acerta no lado certo, mesmo sem Lendária.
- Ouro, Ferro e experiência do baú: iguais.

**Por que alternar:**
1. Uma build pede os **seis** encaixes, e cada masmorra só dá três. Ficar numa só deixa metade do corpo à sorte das Ondas.
2. A primeira vitória de cada uma dá Lendária: abrir a segunda vale logo.
3. As contagens são à parte. Com uma a faltar 1 e outra a faltar 3, há sempre uma melhor hoje, e Missões di-lo.

**Não há** prêmio que encolhe por repetir nem bônus do dia: quem gosta só de uma não perde nada.

### 7.7 O que é dado e o que é código

**Só dados** (`livro/dados/comum/jogo/masmorras.json`, e daí para `projeto/dados/`): a entrada `adegas`, com a `planta` da Galeria copiada e as salas de 7.8; uma paleta `adega` em `locais.json`, partindo da `galeria`, mais quente (`sol` `#FFD9A0`, `ambiente` `#8A86A0`), sem escurecer.

**Código que muda** (pequeno, e a Galeria tem de ficar igual):

| Onde | O quê |
|---|---|
| `masmorra.gd` | `escolher(qual)` troca `qual`, `local` e a partida, só por começar ou fora dela. `regra()` e `premio()` = o de todas com o da masmorra por cima, e `_r` lê-se sempre daí. "A galeria é sua" passa a dado (`venceu`) |
| `atividades.gd` | Um só objeto `masmorra`, como hoje. Fora da partida, `escolher` a da boca mais perto |
| `jornada.gd` | `jogar_masmorra(qual)`; `golpe_no_vazio` e `abalar` chamam também `masmorra.tocar_pipa(onde, raio)` |
| `sorte_da_masmorra.gd` | `_virar` vira também `pipas.onde`, `toneis.onde` e `chaves.pontos` |
| `sala_da_masmorra.gd` | Duas linhas no `match` mais a do chefe, e as pipas: `passo`, `coisas`, `tocar_pipa` |
| `sala_da_forja.gd` | Ler o `junto` de `rpg.json` e pôr o par, como `Ondas._por_o_chefe` |
| `galeria.gd`, `rocha_da_galeria.gd` | Pipas paradas fecham o chão, pelo caminho de `_por_os_montes`; tonéis são sólidos; cor e material da parede vêm de `parede` |
| `sinais_dos_lugares.gd` | A boca vê-se no lugar da masmorra mais perto, não só na Pedreira |
| `metas.gd`, `textos_da_masmorra.gd`, mapa | Uma folha só, a da Lendária mais perto; cada lugar no mapa com a sua |
| `despojos.gd` | A Rara sai do lado do chefe |

**Código novo:** `pipas_da_masmorra.gd` (a pipa inteira: paradas, solta, quem apanha, vinho), `sala_dos_toneis.gd`, `sala_das_chaves.gd`, `sala_da_adega.gd` (herda da Forja).

**Ligações que já servem:** faixa no chão, `Eventos.risco_anunciado` (pede um nó de onde sai: um na boca); correr, `Campones.correr_ate`; descoberto, `Campones.expor`; entrar pelas bocas, `Bando.so_por`.

**Cuidados, vistos no código:**
- `correr_ate` põe a vida em **1**. A sala repõe a vida de quem leva a chave logo a seguir, e guarda-a entre pontos; manda-a correr outra vez depois de tropeçar.
- A pipa **não** entra em `tranqueira()`: é por aí que os lacaios acham o que partir.
- `golpe_no_vazio` só corre quando o golpe não acha ninguém. Por isso o empurrão com o corpo é o modo principal.
- `luta.perigo` guarda um perigo só. A faixa não o usa, e o piloto lê-a da sala.
- `SalaDaForja.da_pedra` lê `regra["pedra"]`, que aqui não há: `SalaDaAdega` usa o da sala de base.

**Save 15**, só acrescenta: `masmorras.guardadas = {}`, a partida a meio da masmorra que não está em uso. Entrar na outra guarda esta e não a perde. O baú por firmar de uma trava a entrada nas duas, como hoje.

**Cenário, tudo por código, nenhuma imagem:** pipa deitada, estante e tonel são **uma malha** de `Pedreiro`, aduelas e três aros, em três medidas. Parede `r_cantaria`, chão `laje` e `cascalho`. Sons que há: rolar `pedrisco`, rebentar `lenha`, chave `compasso_certo`. Até **12 desenhos** a mais numa sala *(estimativa)*; página, **menos de 0,05 MB**.

### 7.8 Dados das salas

As cinco, prontas a copiar. `estante` é peça nova do casario; `pipas.onde` = [x, avanço, giro].
```json
"salas": [
{"id": "rampa", "nome": "Rampa das Pipas", "largura": 24, "lado": 1, "bocas": false, "piso": "laje", "objetivo": "limpar", "diz": "Limpe a sala", "acorda_a_m": 4, "montam_longe_m": 8, "grupos": [["feira", 12, -7, 8.5], ["ceifa", 10, 7, 8.5], ["feira", 12, -1, 12.3]], "vagas": [["milicia", 12], ["carroca", 12], ["romaria", 12], ["milicia", 12]], "pipas": {"onde": [[-3.2, 4.4, 0.8], [3.2, 4.4, -0.8], [2.6, 9.5, 0]]}, "lista_b": {"grupos": [["ceifa", 11, -7, 8.5], ["feira", 12, 7, 8.5], ["ceifa", 11, -1, 12.3]], "vagas": [["romaria", 12], ["milicia", 12], ["carroca", 12], ["milicia", 12]]}, "pecas": [["estante", -10.9, 13, 0.6, 2.0, 0, 1.1], ["estante", 10.9, 12.8, 0.6, 2.0, 0, 1.1], ["barril", -10.8, 1.2, 0.32, 0.32, 0, 0.8], ["barril", -10, 0.9, 0.32, 0.32, 0, 0.8], ["caixote", 10.6, 1.2, 0.4, 0.4, 0.4, 1], ["esteio", 3.3, 15.3, 0.45, 0.3, 0.1, 2.2], ["esteio", 8.7, 15.3, 0.45, 0.3, -0.1, 2.2]]},
{"id": "toneis", "nome": "Os Três Tonéis", "largura": 24, "lado": -1, "bocas": true, "piso": "laje", "objetivo": "esvaziar", "diz": "Fique junto do tonel", "grupos": [["feira", 12, 0, 11.5]], "toneis": {"onde": [[8, 14], [0, 6], [-8, 4]], "raio_m": 1.0, "junto_m": 3.5, "dura_s": 16, "chegam": [[["milicia", 12], ["feira", 12]], [["carroca", 12], ["romaria", 12]], [["milicia", 12], ["carroca", 12]]]}, "pipas": {"onde": [[4.5, 10, 0], [-4.5, 9.5, 0]]}, "lista_b": {"grupos": [["romaria", 12, 0, 11.5]], "toneis": {"chegam": [[["romaria", 12], ["milicia", 12]], [["feira", 12], ["carroca", 12]], [["romaria", 12], ["milicia", 12]]]}}, "pecas": [["estante", 2, 17.2, 2.5, 0.6, 0, 1.1], ["barril", -11.2, 16.8, 0.32, 0.32, 0, 0.8], ["barril", 11.2, 1.0, 0.32, 0.32, 0, 0.8], ["saco", 10.4, 0.9, 0.28, 0.28, 0.7, 0.6], ["esteio", -8.7, 17.3, 0.45, 0.3, 0.1, 2.2], ["esteio", -3.3, 17.3, 0.45, 0.3, -0.1, 2.2]]},
{"id": "chaves", "nome": "Corredor das Chaves", "largura": 24, "lado": 1, "bocas": true, "piso": "laje", "objetivo": "apanhar", "diz": "Apanhe quem leva a chave", "grupos": [["ceifa", 11, 5, 9], ["feira", 11, -4, 14.8]], "chaves": {"quantas": 3, "quem": "vizinha", "vida": 55, "velocidade": 2.4, "descansa_s": 1.2, "cansa_a_s": 8, "cansada_vezes": 0.5, "cansada_descansa_s": 4, "pontos": [[-9.5, 2.6], [0, 2.6], [9.5, 2.6], [9.5, 15.4], [0, 15.4], [-9.5, 15.4]], "com": [["milicia", 8], ["carroca", 8], ["romaria", 8]], "seguem": [["romaria", 8], ["milicia", 8], ["feira", 8]]}, "pipas": {"onde": [[-2.2, 4.2, 1.57], [3, 13.8, 1.57]]}, "lista_b": {"grupos": [["romaria", 11, 5, 9], ["ceifa", 11, -4, 14.8]], "chaves": {"com": [["carroca", 8], ["romaria", 8], ["milicia", 8]], "seguem": [["milicia", 8], ["feira", 8], ["carroca", 8]]}}, "pecas": [["estante", -4.75, 6, 2.75, 0.6, 0, 1.1], ["estante", 4.75, 6, 2.75, 0.6, 0, 1.1], ["estante", -4.75, 12, 2.75, 0.6, 0, 1.1], ["estante", 4.75, 12, 2.75, 0.6, 0, 1.1], ["barril", -11.3, 17.3, 0.32, 0.32, 0, 0.8], ["barril", 11.3, 0.8, 0.32, 0.32, 0, 0.8]]},
{"id": "ladeira", "nome": "Ladeira", "largura": 24, "lado": -1, "bocas": true, "piso": "cascalho", "objetivo": "limpar", "diz": "Cuidado com a pipa", "grupos": [["milicia", 12, -6, 4.4], ["ceifa", 10, 0.5, 14.4], ["feira", 12, 8, 14.4]], "vagas": [["romaria", 12], ["milicia", 12], ["carroca", 12], ["feira", 12], ["romaria", 12], ["milicia", 12]], "solta": {"a_cada_s": 8}, "lista_b": {"grupos": [["romaria", 12, -6, 4.4], ["feira", 10, 0.5, 14.4], ["ceifa", 12, 8, 14.4]], "vagas": [["milicia", 12], ["feira", 12], ["romaria", 12], ["carroca", 12], ["milicia", 12], ["romaria", 12]]}, "pecas": [["barril", -11.2, 0.9, 0.32, 0.32, 0, 0.8], ["lenha", -10.6, 16.9, 1, 0.5, 0, 1], ["esteio", -8.7, 17.3, 0.45, 0.3, 0.1, 2.2], ["esteio", -3.3, 17.3, 0.45, 0.3, -0.1, 2.2], ["caixote", 11, 1.2, 0.4, 0.4, 0.3, 1], ["lasca", -7, 9.5, 0.4, 0.4, 0, 0.3, 0], ["lasca", 6, 9.2, 0.4, 0.4, 0, 0.3, 0]]},
{"id": "adega", "nome": "Adega do Cepo", "largura": 24, "lado": 1, "bocas": true, "piso": "laje", "objetivo": "chefe_da_adega", "diz": "Use a pipa nele", "grupos": [], "chefe": {"quem": "estevao", "em": [0, 14], "vida_vezes": {"normal": 5.0, "tormento_1": 3.7, "tormento_2": 3.5, "tormento_3": 3.1}, "ajudantes": ["milicia", 12], "chama": ["corrida", 8]}, "solta": {"a_cada_s": 7}, "pipas": {"onde": [[-7, 5.6, 0], [7, 5.6, 0], [-7.5, 16, 0], [7.5, 16, 0]]}, "lista_b": {"chefe": {"ajudantes": ["carroca", 10]}}, "pecas": [["estante", 0, 21.2, 4.0, 0.6, 0, 1.1], ["barril", -10.9, 20.7, 0.32, 0.32, 0, 0.8], ["barril", -10.1, 21.1, 0.32, 0.32, 0, 0.8], ["barril", 10.9, 20.7, 0.32, 0.32, 0, 0.8], ["caixote", 10, 21, 0.4, 0.4, 0.5, 1], ["esteio", -11.2, 14, 0.45, 0.3, 1.5, 2.2], ["esteio", 11.2, 14, 0.45, 0.3, 1.5, 2.2]]}
]
```
O resto da entrada `adegas` (`planta`: copiar a da `galeria`, sem mudar nada):
```json
"nome": "Adegas de Vilar", "botao": "Adegas", "lugar": "carvoaria_do_cepo", "nivel": 8,
"boca": {"c": [5.2, -6.3], "giro": 0.12, "frente_m": 2.3, "alcance_m": 2.6},
"chefe": "o Cepo e a Restolha", "da": "peito, pernas e pés", "venceu": "As adegas são suas", "luz": "adega",
"parede": {"material": "r_cantaria", "cor": [0.42, 0.37, 0.32]},
"premio": {"lendaria": {"a_cada": 3, "lado": "pano"}},
"pipa": {
 "empurra_s": 0.25, "encosta_m": 0.45, "treme_s": 0.25, "larg": 1.3, "meia_funda": 0.65, "meia_faixa": 0.75,
 "velocidade": 7, "ate_m": 10, "dano": 26, "dano_em_lacaio": 30, "dano_em_inimigo": 40, "afasta_m": 1.0,
 "vinho": {"raio_m": 2.5, "dura_s": 5},
 "solta": {"velocidade": 8, "aviso_s": 1.2, "primeiro_aviso_s": 2.0},
 "abre": {"folga_m": 0.6, "expoe_s": 7, "expoe_vezes": 2, "outra_vez_s": 10}
}
```
`regra`, `premio` e `pipa` juntam-se campo a campo ao que já há; o que falta vem do de todas.

### 7.9 Passos de construção

Cada um acaba com `testar.py` sem falha e a Galeria a passar nos seus testes.

1. **Duas masmorras.** `escolher`, boca, save 15, e `adegas` só com a Rampa, sem pipas. Prova: entrar, cair, sair, trocar entre as duas a meio.
2. **A pipa parada**, na Rampa: empurrar, rolar, rebentar, vinho. **Fotos, e o usuário pode experimentar.**
3. **A pipa solta**, e a Ladeira.
4. **Tonéis**, depois **Chaves**, cada uma com o piloto ensinado.
5. **O chefe**, baú, lado "pano" e a Rara do lado.
6. **Missões, Mapa, paleta, parede**, as três regras, listas B.
7. **Medir** e ajustar, pela ordem de 7.5. Até três rodadas.

O piloto aprende quatro coisas: ficar no tonel; ir ao ponto para onde a chave corre, não atrás dela; sair da faixa; levar o Cepo à faixa. Sem isto a medida não vale.

### 7.10 Está pronta quando

Piloto: quatro árvores, duas partidas por árvore e dificuldade; níveis 8 e 10 Normal, 14 T1, 20 T2, 26 T3.

1. Da porta ao baú, **6 a 10 min** em todas as faixas; Estêvão cai em **40 a 70 s** (mediana de cada faixa).
2. Acaba **ao menos 7 de cada 8**; entre 10% e 40% têm queda, **também no T2 e no T3**; nenhum lugar da fila faz mais de metade das quedas, com ao menos 10 quedas para contar.
3. **200 sementes** sem luta: há caminho da porta sul a cada porta, boca, grupo, tonel e ponto `k`, com raio de 0,4 m; ninguém dorme dentro de peça ou pipa. E as 36 combinações, com A e B, jogam-se até ao fim com teto de 40, 24 e 14.
4. **Nada depende de pipa:** com todas tiradas, as cinco salas ainda acabam.
5. **Mas a pipa vale a pena:** quem a usa no chefe acaba pelo menos **15% mais depressa** do que quem não a usa. Se não, sobe-se o tempo descoberto.
6. A **classe de prova** (sem lacaios nem corpos, com habilidades) acaba as cinco salas, uma vez com golpe de perto e outra de longe.
7. Cada chave cai em **30 s ou menos** depois de entrar, em nove de cada dez; nenhuma passa de 60 s.
8. Um herói parado na faixa leva **uma** pancada por pipa; um que anda ao ver o aviso não leva nenhuma, do meio da faixa, em 20 de 20.
9. Cem empurrões: a pipa nunca fere quem a empurrou nem os dele, nunca sai da sala, rebenta sempre.
10. Partida a meio em cada masmorra, fechar e reabrir: as duas continuam onde estavam, e cada baú paga uma vez. Saves 2 a 14 abrem.
11. A Lendária e a Rara daqui saem sempre de peito, pernas ou pés; as da Galeria, de arma, cabeça ou braços.
12. A Galeria não mudou: mesmos testes, e tempo por sala dentro da faixa medida. `assinatura()` do vale igual.
13. Página até 49 MB, com **menos de 0,05 MB** a mais; até 110 desenhos, 170 mil triângulos, 140 MB de vídeo.
14. Fotos de cada sala com 24 e 40 de pé: vê-se ele, a faixa e quem leva a chave, no celular.
15. **O que manda:** com as duas abertas, o usuário joga as duas na mesma semana sem ninguém lhe pedir.

### 7.11 Riscos

| Risco | Como se vê | O que se faz |
|---|---|---|
| Empurrar sem querer, a fugir | Pipas gastas sem apanhar ninguém | Subir `empurra_s` para 0,4 |
| A chave aborrece | Critério 7, ou o usuário suspira | Duas chaves em vez de três; depois, mais devagar |
| Os Tonéis são ficar parado | Ninguém sai do círculo nem é apertado | Trazer a pipa solta para perto do tonel do meio |
| A dupla cai depressa com dano em área, que acerta nos dois | Critério 1 | Vida de Constança, não a de Estêvão |
| Dois pesos de masmorra no mesmo objeto | A Galeria falha um teste no passo 1 | Parar aí: os outros passos não começam |
| Página no teto | Critério 13 | Tirar a estante e usar `barril` em fila |

### 7.12 Como ficou, e o que se mediu

**Diferente do desenho**

| O quê | Desenho | Ficou | Porquê |
|---|---|---|---|
| Rampa | Acorda como as outras | `acorda_a_m: 4`, `montam_longe_m: 8` | Da porta já os acordava: nunca se empurrava a primeira pipa com eles a dormir |
| Descoberto | 3 s | **7 s** | Com 3 s, usar a pipa não compensava o tempo de lá chegar |
| Pipa no Cepo | A largura de sempre | Mais **0,6 m** só para ele (`folga_m`) | Ele para a 2 m de quem ataca, à beira da faixa, e a pipa passava-lhe rente |
| Chave | 90 de vida, 2,6 m/s, cansa aos 20 s | 55, 2,4 m/s, 8 s, e cansada descansa 4 s | Uma em cada quatro passava dos 30 s |
| Corredor das Chaves | Grupos de 12 e 12 (97 pessoas) | 8 e 8 (73) | Era a sala de quase metade das quedas nos Tormentos |
| Tormentos 2 e 3 | 28 em cena | **24** | Quedas a mais no Tormento 2 |
| Tonel | 1,75 m de alto | 1,25 m | Tapava quem estava atrás |
| Luz | Uma paleta `adega` | Uma por sala (`galeria_<id>`), com candeias | A Galeria passou a ser assim |

**Piloto** (quatro árvores, seis sementes: 24 partidas por faixa, com a regra da vez sorteada; duas séries de 12)

| | 8 Normal | 14 T1 | 20 T2 | 26 T3 |
|---|---|---|---|---|
| Acaba | 24 de 24 | 24 de 24 | 24 de 24 | 24 de 24 |
| Da porta ao baú, mediana (min) | 6,6 (de 5,4 a 9,6) | 6,9 (de 6,0 a 12,4) | 8,6 (de 6,8 a 21,2) | 8,7 (de 7,2 a 21,0) |
| Fora de 6 a 10 min | 6 | 2 | 10 | 7 |
| Estêvão cai em, mediana (s) | 60 | 54 | 61 | 64 |
| Partidas com queda | 6 (25%) | 5 (21%) | 12 (50%) | 7 (29%) |
| Quedas por lugar, 1 a 5 | 0 / 0 / 3 / 4 / 0 | 0 / 0 / 2 / 4 / 0 | 0 / 11 / 12 / 6 / 0 | 0 / 3 / 7 / 2 / 0 |
| Quedas: Rampa / Tonéis / Chaves / Ladeira / Cepo | 0 / 1 / 3 / 3 / 0 | 0 / 0 / 3 / 3 / 0 | 0 / 4 / 17 / 8 / 0 | 0 / 5 / 6 / 1 / 0 |
| Chaves acima de 30 s | 5 de 72 (a pior, 39 s) | 7 de 72 (a pior, 40 s) | 12 de 72 (a pior, 46 s) | 12 de 72 (a pior, 50 s) |
| Experiência, mediana | 1520 | 2080 | 2478 | 2844 |

- **Tempo por sala, mediana, 8 Normal:** Rampa 54 s, Tonéis 86, Chaves 89, Ladeira 87, Cepo 60.
- **A pipa no Cepo:** 64 lutas com ela e 64 com ela sem efeito, mesmas sementes: 53 s contra 60 s, **12% mais depressa**, com uma pipa por luta, quase sempre por acaso. Com duas ou mais, perto de 25%. Pôr o piloto a ir de propósito à faixa esperar por ela não ajudou: parado, não bate. Nos Tormentos o piloto quase nunca o abriu.
- **Classe de prova** (sem lacaios nem corpos, nível 10): acabou com a Pá e com a Varinha, 2 de 4 partidas cada dentro de 40 min, com muitas quedas.
- **Galeria, na mesma máquina e no mesmo dia:** 6,0 a 7,4 min no nível 10 Normal; no Tormento 2 tem queda em 5 de 8. O Tormento 2 é duro nas duas.
- **Peso com 40 de pé:** 102 desenhos, 173 mil triângulos, 138 MB de vídeo. Página, perto de 0,05 MB a mais.

### 7.13 Tormentos 2 e 3, medidos outra vez *(2027-01-02, as duas masmorras)*

**Causa:** no Tormento 2 entravam de uma vez duas regras da vez e, na Galeria, mais gente em cena e elites de dois poderes. A segunda regra é a que mais pesa: só tirá-la baixou as quedas das Adegas de 17 para 3 em 6 partidas. Com `gente_de_mando` há duas elites por sala, e no Tormento 3 quem mais derruba é a elite das Brasas.

**A medida também enganava:** `medir_masmorra` vestia o herói com Poder 30 em todas as dificuldades. Agora, sem `--poder`, usa o meio do que lá cai (35, 40, 45 nos Tormentos 1 a 3), como `medir_tormento`. Com Poder 30 as mesmas salas dão queda em 45 a 58% no Tormento 2.

**Mudou, para as duas:** uma regra da vez no Tormento 2, e duas só no 3; 24 em cena e um poder por elite em todas as dificuldades (as Adegas já eram assim). Normal e Tormento 1 iguais.

| Piloto, regra sorteada, Poder do lugar | Partidas | Com queda | Quedas por lugar, 1 a 5 | Acaba | Mediana, min (pior) | Chefe, s |
|---|---|---|---|---|---|---|
| Galeria T1 (não mudou) | 16 | 19% | 0 / 3 / 0 / 0 / 1 | 16 | 7,7 (14,9) | 57 |
| Galeria T2, antes | 16 | 69% | 3 / 12 / 7 / 4 / 1 | 15 | 10,9 (20) | 67 |
| **Galeria T2, depois** | 24 | 42% | 1 / 1 / 5 / 13 / 2 | 24 | 8,8 (15,9) | 66 |
| Galeria T3, antes | 16 | 56% | 2 / 4 / 2 / 8 / 0 | 16 | 9,7 (17,6) | 67 |
| **Galeria T3, depois** | 24 | 63% | 0 / 3 / 7 / 16 / 2 | 23 | 10,2 (20) | 72 |
| Adegas T1 (não mudou) | 16 | 0% | nenhuma | 16 | 6,7 (9,5) | 56 |
| Adegas T2, antes | 16 | 81% | 0 / 5 / 16 / 4 / 0 | 15 | 9,3 (20) | 53 |
| **Adegas T2, depois** | 24 | 17% | 0 / 0 / 2 / 2 / 0 | 24 | 7,2 (13,1) | 57 |
| Adegas T3 (não mudou) | 24 | 29% | 0 / 3 / 13 / 2 / 0 | 23 | 8,6 (20) | 58 |

- "Antes" são as sementes 0 a 3 e "depois" as 0 a 5. Nas mesmas 16 partidas do Tormento 2: Galeria de 11 para 4 com queda, Adegas de 13 para 4. Aos 20 min a partida corta-se e conta como não acabada.
- **Tentado e desfeito:** menos atacantes ao mesmo tempo na Galeria (2 no Tormento 2, 1 no 3, em vez de 3). No Tormento 3, nas mesmas 19 partidas, 10 com queda contra 11: não resolve.
- **Fora do alvo:** a **Galeria no Tormento 3** (63%; o alvo é até 40%), com o lugar 4 a fazer 16 de 28 quedas. *Resolvido depois, em baixo.*
- Chave acima de 30 s: 15% no Tormento 2 e 18% no 3. Não se mexeu.
- **Galeria no Tormento 3, resolvida:** nenhuma elite fixa nas salas (`galeria.regra.elites_por_lugar.tormento_3`); ficam as da regra `gente_de_mando`. Em 24 partidas: 8 com queda (33%, eram 15), 24 acabam, mediana 9,4 min (pior 17,1), o Cravo em 69 s, quedas por lugar 0 / 3 / 4 / 3 / 2. Tirar só a do lugar 4 não chegou: 6 de 8 com queda, contra 7 de 8 nas mesmas partidas. Sem `gente_de_mando`, a Galeria do Tormento 3 não tem elite nenhuma.

## 8. A TERCEIRA: Celeiro do Casal

**Em uma frase:** ele abre o caminho pegando fogo aos fardos, e escolhe a hora, porque o mesmo fogo que abre a parede queima quem estiver ao pé, ele ou os outros.

**Joga-se inteira e está medida** (8.12: os números de agora são os de lá e os de `masmorras.json`; os de 8.3 a 8.8 são os do desenho). Desenho de 2027-01-02. *(medido)* = número das Adegas ou da Galeria; *(conta)* = tirado dele, dos JSON ou de um script; *(estimativa)* = palpite a medir. O que aqui não se diz é igual às outras duas (partes 3, 4 e 7).

### 8.1 O que muda

| | Galeria | Adegas | Celeiro |
|---|---|---|---|
| O lugar | Pedra que cai | Pipas que rolam | **Paredes de fardos** que ardem e viram chão livre |
| Quem decide a hora | A sala | Metade a sala, metade ele | **Ele**: nada se abre sem ele, salvo numa sala |
| Como se luta | Ficar e aguentar | Escolher o lado | **Escolher quando deixa vir o grupo seguinte**, e fazê-lo passar pelo fogo |
| Objetivos novos | – | Esvaziar, apanhar | **Escolher** (2 currais de 3), **acompanhar** (o carro), **avançar** (o fogo atrás) |
| Chefe | Um | Dupla | **Uma que se interrompe** |
| Lendária | 1 de 3, ataque | 1 de 3, defesa | **Ele diz o encaixe** |

**Três erros da 7.12, tratados no desenho**

| Erro medido | O que se faz aqui |
|---|---|
| Salas com gente demais: o Corredor das Chaves fazia quase metade das quedas | Cada sala começa com **56 a 73 pessoas** (as de lá ficaram com 73 a 106) e nunca dois grupos novos ao mesmo tempo sem ser ele a abrir. Nos Tormentos, 24 em cena desde o primeiro dia |
| A chave demorava: uma em quatro passava de 30 s | Nenhum objetivo foge nem depende da sorte. O que ele faz tem sítio fixo, e dois têm relógio próprio |
| Truque do chefe acertado só por acaso (12%) | A Caseira **vai a um sítio marcado e fica lá 4,5 s**. É um convite de tempos a tempos, não uma pontaria |

**Onde e quando**
- **Boca:** no **Moinho do Passadiço** (138, 87), que já é do Casal do Souto: `lugar: "moinho_do_passadico"`, `c: [-6.8, 2.2]`, `giro: 0`. Fica a 10 m da mó do compasso e a 1,6 m do carro parado *(conta; ver em foto no passo 1)*. O Casal é uma cidade e não está em `locais`; lugar novo mudaria o sorteio do vale.
- **Nível 10**, sem pedir cidade nem as outras masmorras. Força, 1 + cidades, de 1 a 3.
- Com o moinho a andar não se entra (`espera_pelo_lugar`, como na Carvoaria).

### 8.2 O fardo

Uma regra só, em todas as salas.

| | |
|---|---|
| **O que é** | Um troço de 2,4 × 1,0 m e 1,0 m de alto: não tapa ninguém. Fecha o chão. Os tiros passam por cima |
| **Fila** | Troços encostados, de 1 a 10. O fogo corre por ela; não salta para outra fila |
| **Candeia** | Um troço de cada fila tem uma candeia acesa em cima, com o feixe de convite. **Só por ali se acende** |
| **Quem acende** | Ele, **andando contra a candeia 0,25 s**, ou com um golpe ou tiro dado nela sem inimigo ao alcance. Habilidade em área não acende: gastava-a sem querer. Lacaio também não |
| **Aviso** | Fumo e o círculo laranja no chão a encher, **1,2 s**, raio **2,0 m**. É o mesmo desenho do chão que arde das elites |
| **Corre** | O troço do lado entra em aviso **0,4 s** depois. Vê-se o fogo a andar |
| **Arde** | **4 s**, a ferir quem está a 2,0 m do meio do troço. Enquanto arde continua a fechar o chão |
| **Cinza** | Chão livre até ao fim da sala. Não volta |

**Tempos de uma fila de 10 com a candeia ao meio** *(conta)*: o primeiro vão abre aos **5,2 s**; 0,4 s depois já tem 7 m; aos 7,2 s está toda em cinza.

**Quanto fere**

| Quem | Cada toque (um a cada 0,5 s) | Parado os 4 s |
|---|---|---|
| **Ele** | 5 × força × `dano_deles` da dificuldade: 8,6 em 154 de vida, **6%** | 45%. Da vida cheia nunca mata |
| **Os outros** | 8 × força × `vida_deles` da dificuldade: 14. Palha 25% mais, casa 20% menos, como no resto do jogo | 110: cai toda a gente miúda e o Cepo; o Miliciano fica por um fio |
| **Lacaio** | 6 × força | 82 |
| **Elite e chefe** | O mesmo que os outros | Mal sentem |

- Dois círculos por cima um do outro **não somam**: cada pessoa leva um toque de cada vez, e o relógio é dela.
- Um toque fica abaixo dos 8,3% da vida que fazem tropeçar, em todas as dificuldades *(conta: 6,0 a 6,5%, sem armadura)*. Dá sempre para sair.
- Ao contrário da pedra e da pipa, **cresce com a dificuldade**: com número fixo, nos Tormentos a arma dele deixava de valer.
- Põe Queimadura em quem não tenha já uma mais forte. Os poderes de fogo de qualquer classe aproveitam-na.

**Quem está atrás de uma fila**
- **Dorme até ao primeiro troço cair em cinza.** Aí acorda e vem pelo vão, com os troços do lado ainda a arder: é esse o momento de queimar gente.
- **Se algum acordar antes** (um tiro por cima), a fila **acende-se sozinha**, e eles esperam no lugar até abrir. Ninguém fica preso e ninguém se queima em massa contra uma parede fechada.
- Quem dorme encostado apanha os primeiros toques. É o prêmio de abrir.
- **Ninguém novo entra para trás de uma fila por abrir:** as vagas esperam.

**Casos de borda**
- Ele cai com a fila a arder: a sala recomeça com os fardos todos de pé.
- Quem larga a arma e foge não é ferido (já é regra de `apanhar`).
- A pedra da regra da vez espera enquanto houver aviso ou fogo a menos de 4 m dele: nunca dois avisos no mesmo chão.
- 20 s sem inimigo acordado e com fila por abrir: a seta e a frase apontam a candeia.

**Para as seis classes:** acender é andar, e fugir é andar. Nada pede lacaio, corpo, tiro nem golpe de perto. A cor do lugar é palha, madeira e laranja de fogo: nem verde, nem osso, nem caveira.

### 8.3 As salas

Mesmo terreno: 32 × 124 m, portas, bocas, passagens, 6 ordens, 2 lados, listas A e B. **Conferido por script** nas cinco: com as filas fechadas não se chega a quem está atrás; abertas, chega-se a tudo; obstáculos até 12% do chão; bocas e portas com 2 m livres ou mais.

Plantas: 1 letra = 1 m, norte em cima, câmera do sul. `F` fardo, `L` fardo com a candeia, `1 2 3` e `A B C` grupos que dormem, `a` a `f` caminho do carro, `M` muro baixo, `X` chefe, `m C s b l` meda, carro, saco, barril, lenha, `< >` bocas.

**Sala 1, Eira Fechada (limpar) e lugar do meio, Três Currais (escolher)**
```text
                              #####    #################
                              #b........M......M.......#
#################    #####    #.........M......M.......#
#mmm....................b#    #.........M...C..M...B...#
#mmm.....................#    #.........M......M.......#
#mmm.....................#    #.........M......M.......#
#........................#    #.........MFFLLFFMFFLLLFF#
#.....1.......2..........#    #........................#
#...................LLL..#    <........................>
#........LLL.............#    <........................>
#........................#    <...........1............>
#........................#    #........................#
#FFFFFFFFFFLLFFFFFFFFFFFF#    #........................#
#........................#    #FFLLLFFM................#
#........................#    #.......M................#
#........................#    #.......M................#
#........................#    #...A...M................#
#s.....................l.#    #.......M................#
#ss....................l.#    #.......M...............s#
###########    ###########    #################    #####
```
**Lugares do meio: Carro das Brasas (acompanhar) e Fogo nas Costas (avançar)**
```text
#################    #####    #####    #################
#mmm.....................#    #......................ss#
#mmm.....................#    #........................#
#......e.......f.3.......#    #...........3............#
#........................#    #........................#
#........................#    #........................#
#FFFFFFFFFFFFFFFFFFFFFFFF#    #FFFFFFFFFFFFFFFFFFFLLLFF#
#........................#    #........................#
<........................>    <........................>
<......d..2........c.....>    <.............2..........>
<........................>    <........................>
#........................#    #........................#
#FFFFFFFFFFFFFFFFFFFFFFFF#    #FFLLLFFFFFFFFFFFFFFFFFFF#
#........................#    #........................#
#........................#    #........................#
#...........a......b.....#    #........................#
#...................1....#    #.......1................#
#........................#    #........................#
#b......................s#    #b.......................#
#####    #################    #################    #####
```
**Sala 5, Celeiro da Caseira**
```text
##########################
#mmm.......CCCC.......mmm#
#mmm.......CCCC.......mmm#
#mmm.......CCCC.......mmm#
#......LLL......LLL......#
#........................#
#........................#
#........................#
#..LLL.......X......LLL..#
#........................#
#........................#
#........................#
<........................>
<........................>
<........................>
#........................#
#........................#
#..LLL..............LLL..#
#........................#
#........................#
#........................#
#........................#
#b......................s#
#####    #################
```

| Sala | Ensina | Tensão | Respiro | Dura *(estimativa)* |
|---|---|---|---|---|
| **Eira Fechada** | Não há outra saída: é preciso acender, e recuar | Os dois grupos a vir pelo mesmo vão | A faixa da porta, até ele acender | 50 a 60 s |
| **Três Currais** | Olhar, e escolher contra quem luta | O curral e o grupo das bocas, um de cada lado | Entre um curral e o outro, o tempo que quiser | 75 a 95 s |
| **Carro das Brasas** | Lutar a andar | Cruzar o meio, entre as duas bocas | O carro parado à espera de a fila arder | 85 a 105 s |
| **Fogo nas Costas** | Abrir cedo ou abrir tarde | Os 3 s em que o chão avisa | A faixa do fundo, onde já não arde nada | 70 a 90 s |
| **Celeiro da Caseira** | Nada de novo | O segundo chamado | Os 7 s em que ela está descoberta | 40 a 60 s |

As três do meio trocam de ordem. Se ele entrar na sala 1, já sabe acender; nenhuma das outras pede mais do que isso.

**Eira Fechada.** Uma fila de parede a parede. Atrás, dois grupos; depois, quatro vagas pela porta norte, só com a fila aberta. Há **dois troços soltos**, cada um com a sua candeia, no meio do chão: não abrem nada, são para as vagas. Atrai-se o grupo, encosta-se, sai-se.

**Três Currais.** Um grupo ao meio; três currais fechados, com gente à vista por cima dos fardos. A sala pede **dois**.

| Curral | Quem | Bom para quem |
|---|---|---|
| **Muitos e fracos** | `feira` 14 | Bate em área |
| **Poucos e duros** | `duros` 6, com a elite da sala | Bate forte num só; a elite larga peça |
| **Lobos** | `matilha` 9 | Aguenta, ou bate depressa |

- Por cima de cada candeia, um sinal que já existe e o nome; ao pé, a linha "Muitos e fracos".
- Ao abrir cada um entram 8 pelas bocas; morto o curral, ou com 15 ou menos de pé, mais 12.
- O terceiro fica a dormir e não conta. Se ele o acender, tem de o vencer: não há castigo nem prêmio.
- No lugar 2 dos Tormentos 2 e 3 os duros vêm sem elite, como manda a regra da Galeria.
- **Não é a mesma coisa para todos:** a escolha fecha-se se um par for 25% mais rápido do que os outros em todas as árvores do piloto (critério 6).

**Carro das Brasas.** Um carro de palha com um braseiro atrás. Com ele a **3,5 m ou menos**, anda a **1,1 m/s** por um caminho fixo de 40 m, riscado no chão.
- Aqui as filas não têm candeia: **é o carro que as acende**, ao chegar a 3,1 m. Para, espera a cinza (5,2 s) e segue. São perto de 46 s de caminho, no mínimo *(conta)*.
- Ele longe ou caído: o carro para. Não anda para trás, não se parte, e os inimigos não o travam. Não fere ninguém nem fecha o chão.
- Entra gente em quatro pontos: nas duas filas, a meio do cruzamento e no fim. Com mais de 15 de pé, o grupo espera na `fila`.
- Lacaio não o faz andar. No fim, a sala acaba quando cair quem entrou.

**Fogo nas Costas.** Duas filas cortam a sala em três faixas. A porta sul fecha-se, e o chão atrás dele vai arder.

| Segundos de sala | O que acontece |
|---|---|
| 16 | A 1ª fila acende-se sozinha, se ele ainda não a abriu |
| 23 a 26 | A faixa sul inteira avisa, a encher de sul para norte |
| 26 a 36 | A faixa sul arde |
| 44 | A 2ª fila acende-se sozinha |
| 51 a 54, e 54 a 64 | O mesmo na faixa do meio |
| Depois | Cinza. A faixa do fundo nunca arde |

- **A decisão:** acender cedo dá mais tempo para sair e junta dois grupos; esperar luta com um de cada vez e sai à justa.
- As candeias ficam em lados opostos: atravessa-se cada faixa de ponta a ponta.
- Quando a faixa avisa, a fila da frente já abriu há quase 2 s, sempre *(conta: acende 10 s antes de o chão arder, abre aos 5,2 e acaba aos 8,4)*. A faixa arde com os mesmos toques do fardo, mas 10 s: quem ficar nela parado cai.
- Os que ficam para trás ardem e pagam como mortos por ele. Não rende mais: cada um paga uma vez.
- As vagas não entram com a faixa do meio em aviso ou a arder.
- Quem limpa depressa não espera: morta a gente toda, a sala acaba, mesmo antes dos 64 s.

**Elites:** uma por lugar do meio, no segundo grupo (nos Currais, com os duros); do Tormento 2 em diante, só nos lugares 3 e 4.

### 8.4 O chefe: a Caseira

**Ela tem corpo próprio:** Senhorinha Fagundes (`senhorinha-fagundes`), já no elenco e já no jogo como chefe do Casal e das Ondas (`caseira` em `rpg.json`). Nada se encomenda e nenhum gesto é novo: `walk`, `run`, `attack`, `call_group`, `hit`, `death`.

- **O golpe dela:** acerta aos 0,67 s de animação; com o ritmo 0,8 dá **0,84 s** para reagir *(conta)*. Varre o que o chão mostra, a 1,9 m.
- **O chamado.** 10 s depois de a luta começar, e 15 s depois de cada um acabar, ela larga a luta e corre, a 2,6 m/s, para o **monte de fardos de pé mais perto do jogador**, entre os que estão a 3 m dele ou mais. Encosta-se e chama: `call_group` **três vezes, 4,5 s**, com a barra de `Eventos.andamento` por cima.
  - **Ele acende esse monte:** ela pega fogo, sai 1 m para fora do círculo, para o lado do meio da sala, e fica **descoberta 7 s**, a levar o dobro. Ninguém entra.
  - **Ele não acende:** aos 4,5 s entram **6 `corrida`** pelas bocas, e ela volta à luta.
- **Dá tempo** *(conta)*: o monte está a 9,7 m no pior caso. Correr 2,8 s + encostar 0,25 + aviso 1,2 = **4,3 s**, contra 4,5 s de chamado, sem contar o tempo que ela leva a lá chegar.
- **Nunca é acaso:** o monte escolhido acende o feixe no segundo em que ela parte, e a frase diz "Ela vai chamar gente: fogo nos fardos".
- **Enquanto chama, apanha como sempre.** Quem bate de longe pode só bater: perde o dobro, não a luta.
- **Limites:** no máximo 4 chamados, logo 24 pessoas; seis montes, um por chamado, e sobram dois para gastar nos ajudantes. Um fardo que a apanhe fora do chamado também a abre. No máximo uma vez a cada 10 s. Sem montes, ela chama onde está.
- **Aos 50% de vida** o chamado seguinte vem logo, em vez do reforço de sempre (`chama_grupo_com_vida`): há uma maneira de chamar, não duas.
- Começa com 12 de guarda. Acaba quando caem ela e os que entraram.
- **Não corre atrás dele:** não investe, no Casal nem aqui. Mas cada chamado trá-la para o lado do jogador.

**Vida** *(conta, nível 10, força 3)*: 30 × 5 × 14 × 1,51 = **3.170**. Nas Adegas, 3.400 caíram em 60 s, 57 por segundo *(medido)*. Sem usar o fogo: 56 s. Lá, uma abertura tirou 7 s, e duas ou mais perto de 25% *(medido)*; aqui cabem duas ou três: **perto de 42 s**. Nos Tormentos 1 a 3: 10,4 / 9,8 / 8,7, a mesma descida do Cepo. **Alvo: 40 a 70 s.**

**Para morrer** *(conta, nível 10, força 3, sem peças nem poção)*: o golpe dela tira perto de 32 em 154 de vida: **cinco** golpes. É mais leve do que o Cepo; o aperto vem da guarda e de quem ela chama.

### 8.5 Números de partida

| Sala | Gente | Adegas, para comparar *(medido)* |
|---|---|---|
| Eira | 70 | Rampa: 82 em 54 s |
| Currais | 65 a 73, conforme os que abre | Chaves: 73 em 89 s |
| Carro | 71, e 46 s de caminho no mínimo | Tonéis: 84 em 86 s, com 48 s parados |
| Costas | 56, com relógio | Ladeira: 106 em 87 s |
| Celeiro | 12 a 36 | Cepo: 22 em 60 s |
| **Total** | **perto de 285** | 367 |

- **Tempo** *(estimativa)*: 5 min 20 s a 6 min 50 s de luta, mais 20 a 30 s de passagens: **6 a 7 min e meio** no Normal. O relógio e o caminho seguram o mínimo; a pouca gente segura o máximo.
- **Experiência:** são menos pessoas, e por isso os comuns pagam **34%** e não 27%. Dá perto de 1.500, como as outras (1.520 nas Adegas) *(conta)*. Nenhuma é a melhor para subir de nível.
- **Laços com limite:** 4 chamados, 4 grupos do carro, 2 currais, cada fardo arde uma vez, um toque a cada 0,5 s por pessoa.

**Se sair fora do alvo, por esta ordem:**

| Saiu | Mexe-se em | Não se mexe em |
|---|---|---|
| Mais de 35% com queda | 1. Uma vaga a menos na sala das quedas. 2. Os 8 das bocas nos Currais passam a 6. 3. Vida da Caseira | Vida dos comuns; aviso do fogo |
| Menos de 20% | 1. Duas pessoas a mais por vaga. 2. Relógio das Costas 3 s mais curto | Dano do fogo nele |
| Menos de 6 min | Uma vaga na Eira, outra no Carro | – |
| Mais de 10 min | O carro a 1,3 m/s | – |

Nos Tormentos parte-se do que as Adegas tiverem nesse dia (hoje: 24 em cena, elite com um poder, 3 atacantes a mais). O Tormento 2 está a ser afinado noutro ramo: o que lá ficar decidido para as duas vale aqui.

### 8.6 Prêmio: a Lendária de um encaixe

| | Galeria | Adegas | **Celeiro** |
|---|---|---|---|
| Lendária | 1 de 3 | 1 de 3 | **Ele diz o encaixe; 1 de 2** |
| De onde | Arma, cabeça, braços | Peito, pernas, pés | **Qualquer dos seis** |
| Quando | 1ª vitória e a cada 3 | Igual | 1ª vitória e a cada **4** |
| A Rara de cada vitória | Do lado do chefe | Do lado do chefe | **Do encaixe em que ele veste menos Poder** |

- **Porquê 4 e 2:** acertar em cheio tem de custar, senão as outras duas deixavam de servir. Quem tem metade do corpo fraca vai à Galeria ou às Adegas; quem tem **uma** peça má vem aqui.
- Firmar, ouro, Ferro e experiência do baú: iguais, com a mesma reserva de pontos.
- Os dois poderes são diferentes, e primeiro os que ele ainda não tem. O Poder é o da dificuldade.

**Em toque** (três telas, uma de cada vez):
1. **Firmar um poder**, como nas outras.
2. **"Para onde vai a Lendária?"** Seis cartões, três por linha: o nome do encaixe, a peça que ele veste e "No corpo: Poder 32". O mais fraco leva a fita **"O mais fraco"**. Tocar marca o cartão; o botão **Escolher** confirma. Por baixo: "Depois não se muda".
3. **"Leve uma das duas"**, a tela das peças de hoje, só com dois cartões.

- **Não se volta atrás** da 3 para a 2: senão via as doze peças e escolhia entre todas.
- **Fechar o jogo** em qualquer das telas e abrir: volta à mesma, com as mesmas duas peças. Cada tela guarda antes de se fechar.
- Nada vestido num encaixe: "Nada no corpo", e esse leva a fita.

**Missões e Mapa:** a folha diz "1 Lendária, no encaixe que você escolher"; depois "Faltam 3 vitórias". Entra na escolha da melhor masmorra como as outras.

### 8.7 O que é dado e o que é código

**Só dados** (`livro/dados/comum/jogo/`, e daí para `projeto/dados/`): a entrada `celeiro` em `masmorras.json`, com a `planta` da Galeria copiada e as salas de 8.8; a receita `duros` em `horda.json`, com `peso` 0 para não sair no campo; cinco paletas `galeria_<id>` em `locais.json`, quentes, com luz de fim de tarde a entrar pelas frestas.

**Código que muda** (Galeria e Adegas têm de ficar iguais):

| Onde | O quê |
|---|---|
| `galeria.gd` | `_por_os_fardos`: um troço, uma tranqueira, pelo caminho de `_por_as_pipas` |
| `sorte_da_masmorra.gd` | `_virar` vira também `fardos.filas` (`de` e `ate`), `currais.sao[].em` e `carro.caminho` |
| `sala_da_masmorra.gd` | Quatro linhas no `match`; os fardos ao lado das pipas; quem está `atras` espera; `vagas_esperam`; `raio_dos_grupos_m`; a pedra espera pelo fogo |
| `masmorra.gd`, `jornada.gd` | `golpe_no_vazio` chama também os fardos. **`abalar` não** |
| `campones.gd` | `chamar_em(ponto)`: vai, chama e volta, sem tocar na vida |
| `despojos.gd`, `premios.gd` | Rara do encaixe mais fraco; prêmio pendente `{"encaixe": true}`; `Premios.do_encaixe(...)`, duas peças |
| `escolha.gd`, `principal.gd` | `abrir_encaixe` passa a aceitar título, fita e confirmar, e a tela seguinte |
| `metas.gd`, `textos_da_masmorra.gd` | O que se promete passa a dado (`promete`) |
| `sons_do_jogo.gd` | Nomes novos para sons que há: acender `acende`, correr `sopro`, cinza `lenha`, carro `mo_passa`, chamado `corno` |
| `piloto.gd`, `medir_masmorra.gd` | O que está em 8.9 |

**Código novo:** `fardos_da_masmorra.gd` (a regra inteira: filas, aviso, fogo, toques, cinza, faixa que arde), `fardos_a_vista.gd` (o desenho), `sala_dos_currais.gd`, `sala_do_carro.gd`, `sala_do_fogo_atras.gd`, `sala_da_caseira.gd` (herda da Forja).

**Cuidados, vistos no código:**
- **Uma fila de 10 não pode ser 10 nós:** `CoisasDaMasmorra` faz um nó por coisa, e 20 fardos com sombra seriam 40 desenhos. Uma `MultiMesh` para os fardos, outra para a cinza, outra para os círculos, as chamas numa só malha. **Até 10 desenhos a mais por sala**, 5 mil triângulos.
- **Tranqueira fechada pesa no caminho, não o tapa:** quem está acordado do outro lado anda contra ela. Por isso a regra de esperarem no lugar.
- Cada `abrir` e `fechar` limpa os caminhos lembrados. São até 10 em 4 s: juntar os do mesmo quadro e medir o pico.
- `por_estado` troca a Queimadura que lá está pela nova. Comparar com `golpe_da_queima()` antes, como os lacaios já fazem.
- `correr_ate` põe a vida em **1**, e quem corre não apanha estados. Para a Caseira não serve tal como está.
- `Escolha.abrir_pecas` com duas peças que tenham elemento escreve "Brasa ou geada?". Duas armas do Celeiro caíam nisso.
- As elites `brasa` marcam o chão com o mesmo laranja. Está certo: para ele a resposta é a mesma, sair. Mas os toques delas contam à parte.
- As pipas guardam a sala por referência fraca para se largarem da memória. Os fardos fazem igual.

**Save:** nada muda de versão: as vitórias e as partidas guardadas já aceitam uma masmorra nova *(visto em `_masmorras_de`)*. Só o prêmio pendente ganha um campo, e um save sem ele abre como hoje.

**Cenário, tudo por código, nenhuma imagem nem som novo:** fardo e candeia novos, de `Pedreiro`; `meda`, `carro`, `saco`, `barril`, `lenha` e `muro_baixo` já existem. Paredes `r_madeira`, chão `cascalho` (terra batida) e `laje` no fim. **Página: até 0,05 MB a mais** *(estimativa)*.

### 8.8 Dados das salas

As cinco, prontas a copiar. `filas`: `de` e `ate` são o meio do primeiro e do último troço, [x, avanço]; `candeia` e `ponta` contam de 0; `atras` = os grupos que esperam por essa fila.
```json
"salas": [
{"id": "eira", "nome": "Eira Fechada", "largura": 24, "lado": 1, "bocas": false, "piso": "cascalho", "objetivo": "limpar", "diz": "Limpe a sala", "grupos": [["ceifa", 10, -6.5, 11.6], ["feira", 12, 1.5, 11.8]], "vagas": [["milicia", 12], ["carroca", 12], ["romaria", 12], ["milicia", 12]], "fardos": {"vagas_esperam": true, "filas": [{"de": [-10.8, 6], "ate": [10.8, 6], "quantos": 10, "candeia": 4, "atras": [0, 1]}, {"de": [-2.6, 9.6], "ate": [-2.6, 9.6], "quantos": 1, "candeia": 0}, {"de": [8.4, 10.4], "ate": [8.4, 10.4], "quantos": 1, "candeia": 0}]}, "lista_b": {"grupos": [["feira", 12, -6.5, 11.6], ["ceifa", 10, 1.5, 11.8]], "vagas": [["romaria", 12], ["milicia", 12], ["carroca", 12], ["milicia", 12]]}, "pecas": [["meda", -10.6, 14.6, 0.9, 0.9, 0, 1.6], ["saco", -11.2, 1.0, 0.28, 0.28, 0, 0.6], ["saco", -10.5, 0.8, 0.28, 0.28, 0.7, 0.6], ["lenha", 10.6, 1.0, 1.0, 0.5, 0, 1.0], ["barril", 11.3, 15.2, 0.32, 0.32, 0, 0.8]]},
{"id": "currais", "nome": "Três Currais", "largura": 24, "lado": -1, "bocas": true, "piso": "cascalho", "objetivo": "escolher", "diz": "Abra dois currais", "grupos": [["feira", 10, -1, 8.6]], "currais": {"abrir": 2, "raio_m": 2.0, "sao": [{"fila": 0, "em": [-8.4, 2.4], "gente": ["feira", 14], "nome": "Muitos e fracos", "sinal": "s_grupo"}, {"fila": 1, "em": [8.4, 15.4], "gente": ["duros", 6], "elite": true, "nome": "Poucos e duros", "sinal": "s_coroa"}, {"fila": 2, "em": [1, 15.4], "gente": ["matilha", 9], "nome": "Lobos", "sinal": "s_laminas"}], "com": [["milicia", 8], ["carroca", 8]], "seguem": [["romaria", 12], ["milicia", 12]]}, "fardos": {"filas": [{"de": [-10.8, 5.3], "ate": [-6, 5.3], "quantos": 3, "candeia": 1}, {"de": [6, 12.7], "ate": [10.8, 12.7], "quantos": 3, "candeia": 1}, {"de": [-1.4, 12.7], "ate": [3.4, 12.7], "quantos": 3, "candeia": 1}]}, "lista_b": {"grupos": [["ceifa", 10, -1, 8.6]], "currais": {"com": [["carroca", 8], ["feira", 8]], "seguem": [["milicia", 12], ["romaria", 12]]}}, "pecas": [["muro_baixo", -4.6, 2.9, 2.9, 0.22, 1.5708, 0.7], ["muro_baixo", 4.8, 15.1, 2.9, 0.22, 1.5708, 0.7], ["muro_baixo", -2.8, 15.1, 2.9, 0.22, 1.5708, 0.7], ["saco", 11.2, 0.9, 0.28, 0.28, 0.4, 0.6], ["barril", -11.2, 17.2, 0.32, 0.32, 0, 0.8]]},
{"id": "carro", "nome": "Carro das Brasas", "largura": 24, "lado": 1, "bocas": true, "piso": "cascalho", "objetivo": "acompanhar", "diz": "Fique junto do carro", "raio_dos_grupos_m": 2.0, "grupos": [["ceifa", 9, 7.5, 2.8], ["romaria", 12, -3, 9.4], ["feira", 10, 4.5, 15.6]], "carro": {"caminho": [[-1, 3.2], [6, 3.2], [6, 9.9], [-6, 9.9], [-6, 15.4], [2.5, 15.4]], "junto_m": 3.5, "velocidade": 1.1, "acende_a_m": 3.1, "chegam": [["fila_0", ["milicia", 10]], ["ponto_3", ["carroca", 10]], ["fila_1", ["romaria", 10]], ["fim", ["milicia", 10]]]}, "fardos": {"filas": [{"de": [-10.8, 6.2], "ate": [10.8, 6.2], "quantos": 10, "ponta": 7, "atras": [1]}, {"de": [-10.8, 12.9], "ate": [10.8, 12.9], "quantos": 10, "ponta": 2, "atras": [2]}]}, "lista_b": {"grupos": [["feira", 9, 7.5, 2.8], ["ceifa", 12, -3, 9.4], ["romaria", 10, 4.5, 15.6]], "carro": {"chegam": [["fila_0", ["carroca", 10]], ["ponto_3", ["feira", 10]], ["fila_1", ["milicia", 10]], ["fim", ["carroca", 10]]]}}, "pecas": [["meda", -10.6, 16.8, 0.8, 0.8, 0, 1.4], ["saco", 11.2, 0.9, 0.28, 0.28, 0, 0.6], ["barril", -11.2, 0.9, 0.32, 0.32, 0, 0.8]]},
{"id": "costas", "nome": "Fogo nas Costas", "largura": 24, "lado": -1, "bocas": true, "piso": "cascalho", "objetivo": "avancar", "diz": "Siga em frente: o fogo vem atrás", "raio_dos_grupos_m": 2.0, "grupos": [["milicia", 12, -5, 2.9], ["feira", 12, 1, 9.2], ["ceifa", 10, -1, 15.6]], "vagas": [["romaria", 10], ["milicia", 12]], "fogo_atras": {"faixas": [{"de": 0, "ate": 5.5, "aos_s": 26}, {"de": 5.5, "ate": 11.9, "aos_s": 54}], "aviso_s": 3, "dura_s": 10, "abre_antes_s": 10}, "fardos": {"filas": [{"de": [-10.8, 6], "ate": [10.8, 6], "quantos": 10, "candeia": 1, "atras": [1]}, {"de": [-10.8, 12.4], "ate": [10.8, 12.4], "quantos": 10, "candeia": 8, "atras": [2]}]}, "lista_b": {"grupos": [["romaria", 12, -5, 2.9], ["ceifa", 12, 1, 9.2], ["feira", 10, -1, 15.6]], "vagas": [["milicia", 10], ["carroca", 12]]}, "pecas": [["saco", 11.2, 17.1, 0.28, 0.28, 0, 0.6], ["saco", 10.5, 17.3, 0.28, 0.28, 0.7, 0.6], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8]]},
{"id": "celeiro", "nome": "Celeiro da Caseira", "largura": 24, "lado": 1, "bocas": true, "piso": "laje", "objetivo": "chefe_do_celeiro", "diz": "Derrube a Caseira", "grupos": [], "chefe": {"quem": "caseira", "em": [0, 14], "vida_vezes": {"normal": 14.0, "tormento_1": 10.4, "tormento_2": 9.8, "tormento_3": 8.7}, "ajudantes": ["milicia", 12]}, "chamado": {"primeiro_s": 10, "a_cada_s": 15, "no_maximo": 4, "velocidade": 2.6, "longe_dele_m": 3, "dura_s": 4.5, "gestos": 3, "traz": ["corrida", 6]}, "fardos": {"filas": [{"de": [-8.6, 5.6], "ate": [-8.6, 5.6], "quantos": 1, "candeia": 0}, {"de": [8.6, 5.6], "ate": [8.6, 5.6], "quantos": 1, "candeia": 0}, {"de": [-8.6, 14.4], "ate": [-8.6, 14.4], "quantos": 1, "candeia": 0}, {"de": [8.6, 14.4], "ate": [8.6, 14.4], "quantos": 1, "candeia": 0}, {"de": [-4.4, 18.4], "ate": [-4.4, 18.4], "quantos": 1, "candeia": 0}, {"de": [4.4, 18.4], "ate": [4.4, 18.4], "quantos": 1, "candeia": 0}]}, "lista_b": {"chefe": {"ajudantes": ["carroca", 10]}}, "pecas": [["carro", 0, 20.9, 1.6, 0.9, 0, 1.2], ["meda", -10.7, 20.7, 0.9, 0.9, 0, 1.6], ["meda", 10.7, 20.7, 0.9, 0.9, 0, 1.6], ["saco", 11.2, 0.9, 0.28, 0.28, 0, 0.6], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8]]}
]
```
O resto da entrada `celeiro` (`planta`: copiar a da `galeria`, sem mudar nada):
```json
"nome": "Celeiro do Casal", "botao": "Celeiro", "artigo": "o", "de": "do celeiro", "em": "no celeiro",
"venceu": "O celeiro é seu", "vencida": "Celeiro vencido", "resta": "No Moinho, ainda por fazer",
"lugar": "moinho_do_passadico", "nivel": 10, "espera_pelo_lugar": true,
"boca": {"c": [-6.8, 2.2], "giro": 0, "frente_m": 2.3, "alcance_m": 2.6},
"chefe": "a Caseira", "da": "no encaixe que você escolher", "promete": "1 Lendária, no encaixe que você escolher",
"parede": {"material": "r_madeira", "cor": [0.46, 0.36, 0.25]},
"premio": {"lendaria": {"a_cada": 4, "encaixe": "escolhe", "escolhe_1_de": 2}, "peca_em": "mais_fraco"},
"regra": {"em_cena": {"normal": 24, "tormento_2": 24}, "poderes_da_elite": {"normal": 1, "tormento_2": 1}, "xp_dos_comuns": 0.34},
"fardo": {
 "larg": 2.4, "meia_funda": 0.5, "alto": 1.0, "empurra_s": 0.25, "encosta_m": 0.45,
 "aviso_s": 1.2, "corre_s": 0.4, "arde_s": 4, "raio_m": 2.0, "bate_a_cada_s": 0.5,
 "dano": 5, "dano_em_lacaio": 6, "dano_em_inimigo": 8, "pedra_espera_a_m": 4, "lembra_s": 20,
 "abre": {"expoe_s": 7, "expoe_vezes": 2, "outra_vez_s": 10, "sai_m": 1.0}
}
```
Em `horda.json`, `receitas`:
```json
"duros": {"quantos": [6, 6], "peso": 0, "onde": [], "escudo": ["cepo", "miliciano", "fornada", "miliciano"], "fraco": {"ajudante": 1}}
```

### 8.9 Passos de construção

Cada um acaba com `testar.py` sem falha e as outras duas masmorras a passar nos seus testes.

1. **O fardo, só com a Eira.** Entrada `celeiro`, boca, fila, candeia, aviso, fogo, cinza, quem espera atrás. Fotos no celular com 24 e 40 de pé, e conta de desenhos. **Prova o maior risco: se o fogo não se lê, para-se aqui.**
2. **Três Currais e Fogo nas Costas**: só usam o que o passo 1 já faz, mais a faixa que arde.
3. **O Carro.**
4. **A Caseira**, com o piloto a saber ir ao monte dela.
5. **Baú: o encaixe em toque**, a Rara do mais fraco, fechar e reabrir em cada tela. **Joga-se inteira: o usuário joga aqui.**
6. **Missões, Mapa, paletas, sons, regras da vez, listas B.**
7. **Medir e ajustar**, pela ordem de 8.5. Até três rodadas.

**O piloto aprende:** sair do círculo e da faixa; acender a candeia quando já não há ninguém acordado, e antes do relógio nas Costas; escolher dois currais, à sorte ou por pedido (`--currais=0,2`); andar com o carro; ir ao monte da Caseira enquanto ela chama. E uma opção para **não** usar o fogo no chefe, para medir o que ele vale.

### 8.10 Está pronta quando

Piloto: quatro árvores, seis sementes, 24 partidas por faixa; níveis 10 Normal, 14 T1, 20 T2, 26 T3, com a regra da vez sorteada.

1. Da porta ao baú, mediana de **6 a 10 min** em todas as faixas, e ao menos 20 das 24 partidas lá dentro.
2. Acabam **24 de 24**; entre **20% e 35%** têm queda, também nos três Tormentos; nenhuma sala faz mais de metade das quedas da faixa, com ao menos 10 para contar.
3. A Caseira cai em **40 a 70 s** (mediana de cada faixa).
4. **O truque não é sorte:** o piloto que tenta acerta **7 em cada 10 chamados** ou mais, no Normal e no Tormento 2; e acaba a luta **20% mais depressa** do que o que não tenta, em 64 lutas de cada, mesmas sementes.
5. Sem nunca acender um monte, a Caseira também cai.
6. Nos Currais, nenhum par é o mais rápido nas **quatro** árvores por mais de 25%, e cada curral está no melhor par de ao menos uma.
7. **200 sementes** sem luta: com as filas abertas há caminho da porta a tudo; ninguém dorme dentro de peça ou fardo, nem fora do seu curral. As 36 combinações, com A e B, jogam-se até ao fim com teto de 40, 24 e 14.
8. **Ninguém preso:** em 24 partidas, ninguém acordado fica mais de 10 s atrás de uma fila de pé, e nenhuma vaga entra para trás de uma.
9. Um herói parado ao lado de um fardo perde **até 50%** da vida e fica de pé; um que anda ao ver o aviso não leva nenhum toque, em 20 de 20. Nas Costas, um que só anda de candeia em candeia chega ao fundo sem levar fogo, em 20 de 20.
10. Cem filas acesas: todas acabam em cinza, nenhuma por uma habilidade em área nem por um lacaio.
11. A **classe de prova** (sem lacaios nem corpos, com habilidades) acaba as cinco salas, uma vez com golpe de perto e outra de longe.
12. A Lendária sai sempre do encaixe tocado; fechar o jogo em cada uma das três telas e reabrir dá as mesmas peças e paga **uma vez só**.
13. Galeria e Adegas não mudaram: mesmos testes, e tempo por sala dentro da faixa medida. `assinatura()` do vale igual.
14. Página até 49 MB, com **até 0,05 MB** a mais; até **120 desenhos**, 180 mil triângulos e 145 MB de vídeo com 40 de pé e uma fila inteira a arder; nenhum quadro acima de 50 ms quando a fila abre.
15. Fotos num ecrã de 6 polegadas com 24 e 40 de pé: vê-se ele, a candeia, o aviso e o que já é cinza. Três pessoas que nunca a viram, ou o usuário sozinho, apontam a candeia em menos de 5 s.
16. **O que manda:** o usuário acende uma fila de propósito para queimar gente, sem ninguém lhe dizer.

### 8.11 Riscos

| Risco | Como se vê | O que se faz |
|---|---|---|
| **Laranja a mais:** fardo claro, fogo, aviso e elite das Brasas ao mesmo tempo | Fotos do passo 1 | Escurecer a palha, nunca o aviso. Depois, chamas só nos troços, sem encher o círculo |
| O vão é um funil, e quem fica à boca dele ganha sem risco | A Eira sem quedas e em menos de 40 s | Candeia mais perto do meio e `corre_s` a 0,25: a parede cai quase toda de uma vez |
| O fogo mata os grupos sozinho | Mais de 40% dos comuns caem a arder | `dano_em_inimigo` de 8 para 6. Não mexer no tempo |
| Lacaios ficam a arder: o Necromante perde o exército e a culpa não é dele | Mais de metade dos lacaios mortos pelo fogo | Ensinar-lhes a contornar o círculo; se não bastar, `dano_em_lacaio` a 3 |
| O carro aborrece, como a chave | A sala acima de 105 s, ou o usuário suspira | 1,3 m/s; depois, cortar o último troço do caminho |
| O relógio das Costas mete medo a quem é novo | Mais de metade das quedas lá, no Normal | Primeira faixa aos 32 s, segunda aos 64 |
| Os 46 s do carro e o relógio dão o mesmo tempo a fortes e fracos | Partidas todas entre 6 e 7 min | Está certo para esta masmorra. Não copiar para a quarta |
| Encaixe à escolha mata as outras duas | O usuário só joga esta | `a_cada` de 4 para 5; nunca baixar as outras |
| A boca do Moinho choca com a mó ou com o rio | Foto do passo 1 | Passar para o outro lado do terreiro, no mesmo lugar |
| Página no teto: 48,7 hoje | Critério 14 | Tirar as paletas próprias e usar duas para as cinco salas |

**O que ficou diferente**

| O desenho dizia | Ficou | Porquê |
|---|---|---|
| A boca das outras masmorras | Uma boca de tábua e colmo, com a porta aberta (`boca.de_tabua`) | A de rocha no meio do terreiro não dizia celeiro |
| A seta mostra a candeia aos 20 s | Mostra-a logo que não haja ninguém acordado; a **frase** é que espera os 20 s | Sem isto a seta não tinha para onde apontar |
| A cinza | A palha desfaz-se em 0,4 s e fica um chão queimado, com brasa que se apaga em 4 s | Uma faixa de cinza escura lia-se como uma vala |
| Até 24 em cena | 24 **fora os que dormem atrás de uma fila por abrir**, sem passar do teto da máquina. Se não couberem, vê-se um bocado de cada grupo e o resto vem das bocas | Os Currais têm 10 ao meio e 29 atrás dos fardos; contados, o grupo do meio não cabia |
| Nada sobre sustos | Quem está atrás de uma fila não se assusta com um morto que se ergue ao pé | Acordavam um a um, encostavam-se aos fardos e a sala não acabava |
| Nos Currais, mais 12 com o curral morto **ou** 15 de pé | Só com 15 ou menos de pé, como as vagas de todas as salas | Com o curral morto já há sempre menos de 15, ou quase |
| O terceiro curral fica a dormir | Ao vencer a sala, os de lá largam tudo e fogem | Sumiam à vista dele |
| "Siga em frente: o fogo vem atrás" | "Siga em frente: o fogo vem em 12 s" | A hora é o que ele precisa de saber |
| Lacaios, a ensinar se for preciso | Já saem do círculo e da faixa quando não têm com quem lutar | Na Eira levavam 25 a 46 toques; agora 3 a 15 |
| Chamas e círculos | Cada círculo acaba a meio caminho do vizinho, e a fila inteira é uma mancha só | Dez círculos uns por cima dos outros não se liam |
| Nada sobre tropeçar no fogo | O fogo fere e não faz tropeçar; e quem dorme atrás de uma fila volta a dormir se alguma coisa o fizer tropeçar | Duas vezes por segundo, prendia alguns 9 s seguidos; e um estouro por cima dos fardos deixava-os presos no gesto |
| O caminho do carro com 6 pontos | Mais um, a meio do corredor (`ponto_3`) | O terceiro grupo vinha depois da segunda fila, e não antes |
| "Volte para junto do carro" | "Volte para o carro: faltam 23 m" | Cabe numa linha, e diz quanto falta |
| O carro acaba e some | Fica no fundo da sala | Sumia à vista dele |
| A Caseira faz o gesto 3 vezes em 4,5 s | Repete-o enquanto dura a barra | O gesto dela não cabe certo três vezes; a barra é que conta |
| Nada sobre golpes que a façam tropeçar | Enquanto vai e chama não tropeça; atordoada, a barra para | Sete lacaios calavam-na sem fogo, ou esticavam o chamado para 12 s |
| "Depois não se muda" por baixo dos cartões | Por baixo do título | No celular deitado não cabe mais uma linha com o botão |

### 8.12 Como ficou, e o que se mediu *(2027-01-02)*

No Normal não caía ninguém em 8 partidas, e a mediana era 4:58.

| O quê | Desenho | Ficou | Porquê |
|---|---|---|---|
| Vagas da Eira | 4 de 12 | 6 de 14 | Curta |
| Currais: entram ao abrir / depois | 8 / 12 | 10 / 18 | Fácil |
| Carro: chegam | 4 grupos de 10 | 6 de 12 (mais em `ponto_1` e `ponto_5`) | Curto |
| Costas: vagas; relógio | 10 e 12; 26 e 54 s | 12, 14 e 14; 23 e 51 s | Fácil |
| Elites no Normal, lugares 1 a 5 | 0/1/1/1/0, um poder | **1/2/2/2/0, dois poderes** | Foi o que trouxe as quedas: só com mais gente, ou mais atacantes, ninguém caiu em 48 partidas |
| Em cena no Normal | 24 | 32 | Idem |
| Elites do Difícil em diante | 0/1/1/1/0; 0/0/1/1/0 do Tormento 2 | Difícil 0/1/1/1/0, um poder; **T1 e T2 0/1/2/2/0, T3 0/1/1/1/0, dois poderes** | Com as do Normal, o Difícil tinha queda em 4 de 4; com um poder, os Tormentos saíam mais leves do que o Normal |
| Vida da Caseira, Normal / Difícil / T1 / T2 / T3 | 14 / 14 / 10,4 / 9,8 / 8,7 | 21 / 13 / 13,5 / 11,5 / 10,6 | Perto do mínimo: 38 s no Normal e 35 no T1, na medida a meio |
| Descoberta, leva | 2 vezes | 2,5 vezes | O fogo valia 12 a 13% |
| Os comuns pagam | 34% | 28% | Mais gente, a mesma experiência |

`da_faixa` aceita agora uma linha para qualquer dificuldade acima do Normal; sem ela, usa a de baixo.

*(A tabela seguinte é a medida antes do acerto dos Tormentos; o Normal e o Difícil não mudaram de números.)*

| Piloto, regra sorteada | 10 Normal | 10 Difícil | 14 T1 | 20 T2 | 26 T3 |
|---|---|---|---|---|---|
| Partidas, e acabam | 24, todas | 8, todas | 16, todas | 16, todas | 16, todas |
| Com queda | 7 (29%) | 3 | 2 (12%) | 1 (6%) | 2 (12%) |
| Mediana, min (pior) | 7,2 (9,3) | 7,7 (10,2) | 7,4 (10,2) | 7,4 (16,6) | 8,1 (13,7) |
| Caseira, mediana (s) | 64 | 60 | 51 | 53 | 45 |
| Quedas por lugar | 0/5/1/1/0 | 0/2/1/0/0 | 0/0/0/2/0 | 0/0/3/0/0 | 0/0/1/1/0 |
| Chamados calados pelo fogo | 69 de 73 | – | 41 de 45 | 33 de 40 | 35 de 39 |
| Experiência, mediana | 1470 | – | 1917 | 2296 | 2626 |

- **O fogo na Caseira:** 63 s com ele e 80 s sem, **21% mais depressa**, em 16 lutas de cada no Normal, mesmas sementes (o critério 4 pede 64).

**Tormentos acertados** *(2027-01-02, quatro árvores, sementes 0 a 5, regra sorteada; já com a porta emendada)*

| | 10 Fácil | 14 T1 | 20 T2 | 26 T3 |
|---|---|---|---|---|
| Partidas; acabam em 20 min | 8; 8 | 24; 24 | 24; **23** | 24; 24 |
| Com queda, antes | por medir | 2 de 16 (12%) | 1 de 16 (6%) | 2 de 16 (12%) |
| **Com queda, depois** | **0 de 8** | **6 (25%)** | **8 (33%)** | **6 (25%)** |
| Mediana, min (pior) | 5,5 (6,9) | 7,6 (14,3) | 8,8 (20, cortada) | 9,3 (13,5) |
| Caseira, mediana (s) | 52 | 48 | 52 | 54 |
| Quedas por lugar, todas | 0 | 0/6/1/4/0 | 0/6/10/4/0 | 3/1/0/3/0 |
| Chamados calados pelo fogo | – | 55 de 58 | 51 de 57 | 62 de 68 |
| Experiência, mediana | 1420 | 1952 | 2320 | 2639 |

- **O que trouxe as quedas foi o segundo poder, não a elite a mais:** no T1, 0/2/2/2/0 com um poder deu 0 quedas em 8; com dois, 5 em 12, quase metade nos Currais. No T2, 0/1/1/2/0 deu 7 em 24, mas 10 das 16 quedas nas Costas. No T3, 0/1/2/1/0 deu 8 em 18.
- **Fica no limite:** no T1 os Currais fazem 6 das 11 quedas (55%); no T2 o Carro faz 10 das 20, e 8 delas são de uma só partida.
- **Por resolver, o Carro no T2 com `gente_de_mando`:** são três elites. Uma partida da árvore `aguenta` passou dos 20 min; com mais tempo acabou aos 30, com 10 quedas no Carro, 22 min nele. É duro, não está preso, e largar a regra à terceira queda não lhe bastou.
- **A porta fechava inimigos do lado de fora (emendado):** quando a luta começava na passagem, `fechar_porta` trazia os lacaios para dentro e deixava lá o inimigo. Com um vivo lá fora a sala não se vencia: numa partida do T1 ficou parada 15 min no Carro. Agora a porta espera que ele entre (`teste_a_porta_nao_fecha_inimigo_la_fora`).
- **Gente parada, por explicar:** antes, no T3, um Ajudante ficou 49 s longe dele nas Costas. Depois da emenda da porta ainda houve outro, 46 s na boca do lado dos Currais (x −13,7), também no T3; a sala acabou à mesma. Não é a porta, ou não é só ela.

**No Fácil:** a mesma linha do Difícil, uma elite por lugar do meio com um poder e 24 em cena. Medido: nenhuma queda em 8, mais leve do que o Normal.

## 9. A QUARTA: Cisterna de Pedralva

**Em uma frase:** a água nunca some, só muda de lado, e ele decide quem luta com os pés nela.

**Construída e aberta ao jogador em 2027-01-02. O que segue é o desenho; 9.12 diz como ficou e manda sobre o resto.** *(medido)* = número da 7.12; *(conta)* = tirado dos JSON, do código ou de um script; *(visto)* = lido no código de hoje; *(estimativa)* = palpite a medir. O que aqui não se diz é igual às outras (partes 3, 4, 7 e 8). Onde diz **"o do Celeiro"**, lê-se o que estiver em `masmorras.json` no dia de construir: esses números estão a ser afinados noutro ramo e não se copiam daqui.

### 9.1 O que muda

| | Galeria | Adegas | Celeiro | Cisterna |
|---|---|---|---|---|
| A pergunta | Aguento aqui? | De que lado empurro? | Quando abro? | **Onde quero a água?** |
| O lugar | Fere | Fere | Fere e abre | **Não fere ninguém: prende** |
| Volta atrás | – | Não | Não | **Sim:** o que se enche, esvazia-se |
| Objetivos novos | – | Esvaziar, apanhar | Escolher, acompanhar, avançar | **Abrir** (três comportas), **apagar** (três braseiros) |
| Chefe | Um | Dupla que corre | Uma que se interrompe | **Dupla que também manda na água** |
| Lendária | Ataque | Defesa | O encaixe | **O poder que falta** |

**Porque não é uma porta com outro nome:** abrir uma comporta tira a água de um sítio e **põe-na noutro**. Cada passagem aberta custa chão seco, ou põe na água quem ia chegar por ali.

**Onde e quando**
- **Boca:** no **Arraial da Vigia** (22, 150), que já é de Pedralva e fica a 80 m dela: os vigias guardam a água da vila. `lugar: "arraial_da_vigia"`, `c: [7.2, 6.4]`, `giro: 0`. Ele fica a 11 m do meio, fora dos 9 do arraial, e a 5,7 m ou mais de qualquer ponto da ronda, que vê a 5 *(conta; ver em foto, que a boca fica à beira do mato)*: entra-se sem acordar ninguém e sem começar a atividade. Lugar novo mudaria o sorteio do vale; a Ermida, a outra de Pedralva, já tem as Ondas.
- Com o arraial a andar não se entra (`espera_pelo_lugar`). Depois de feito não volta, e a boca fica livre para sempre.
- **Nível 12**, sem pedir cidade nem as outras. Segue a escada 6, 8, 10. É quando o vale costuma acabar (8 a 12, `sem-fim.md` 3): a build já anda, e o que apetece é experimentar outra. Força, 1 + cidades, de 1 a 3.

### 9.2 A água

Uma regra só, em todas as salas: **cada comporta liga dois tanques, e a água está num ou no outro.**

| | |
|---|---|
| **Raso** | Um retângulo de chão com beira de pedra. Cheio, tapa os pés: passa-se, devagar. Vazio, é chão molhado como outro qualquer |
| **Fundo** | Cheio, fecha o chão; os tiros passam por cima. Só esvazia, uma vez, e fica aberto até ao fim da sala. Nunca se fecha com gente dentro |
| **Comporta** | Uma roda de ferro num poste baixo, com o feixe de convite. Um risco claro no chão diz para que tanque vai a água, **antes** de ele lhe tocar |
| **Quem a gira** | Ele, **andando contra ela 0,25 s**, ou com um golpe ou tiro que não apanhe ninguém. É o gesto da pipa e da candeia. Habilidade em área não; lacaio também não |
| **Aviso** | 1,2 s: o risco acende de uma ponta à outra e a beira do tanque que vai encher pisca a **branco**. Laranja é o que fere; isto não fere |
| **Muda** | 1,5 s, um a encher e o outro a vazar. Quem dorme no que enche acorda |
| **Descansa** | A roda gira sozinha mais 6 s e não obedece. Vê-se parar |

**O que faz a quem está num raso cheio**

| Quem | O quê | Porquê |
|---|---|---|
| **Os outros** | Andam e batem **35%** mais devagar | É a Lentidão que já existe, renovada enquanto lá estiverem |
| **Quem veste ferro** (Miliciano, Cravo, Almotacé: a matéria `ferro` de `elementos.json`) | **50%** | O ferro pesa. Aprende-se com os Milicianos na sala 1, e é o segredo do chefe |
| **Ele** | Anda **20%** mais devagar. Bate e esquiva-se igual | Corre a 2,7 m/s e um Cepo a 1,4 *(conta)*: ganha distância a todos menos ao lobo, e atravessar é uma escolha, não um castigo |
| **Lacaio** | 20% | O mesmo que o dono |
| **Todos os outros, e mais 4 s depois de sair** | Ficam **Molhados** | Estado que já existe; hoje só vem do degelo |

**O que muda nos elementos**, de qualquer classe:
- **Fogo:** a Queimadura fere metade em quem está Molhado *(já é regra)*. O chão que arde das elites **apaga-se** quando o tanque por baixo enche.
- **Frio:** em quem está na água, gela logo, sem passar pela Lentidão. Já sai do código de hoje, porque a água é Lentidão *(visto)*.
- **Raio:** em quem está Molhado salta para mais **2** Molhados a até 4 m, com 30% do golpe, no máximo uma vez por segundo em cada um. É a Descarga de `livro/elementos.md`, por construir. Quem recebe o salto não o passa.

**Serve às seis classes.** A roda é andar; sair da água é andar. Nada pede lacaio, corpo, tiro, golpe de perto nem elemento.

| Classe | Onde quer a água |
|---|---|
| Necromante | Nos outros: a Corrente salta, o Sopro gela, e os lacaios esperam na beira |
| Cavaleiro da Morte | À frente da linha: chegam um a um, e os Milicianos por último |
| Bruxa das Águas | Nos outros, sempre: já traz poderes que aproveitam Molhado |
| **Bruxa do Fogo** | **Longe:** luta no seco, e a água é o muro das costas |
| Clérigo Sombrio | Nos outros: dá tempo de os assentar |
| Caçador Sombrio | Entre ele e os outros: mais tiros antes de o alcançarem |

Hoje só o Necromante se joga; as outras cinco provam-se com a classe de prova (critério 10).

**Sempre verdade**
- **A água não tira vida a ninguém**, nem empurra, nem afoga. É ele que acaba o trabalho: no Celeiro, o fogo podia limpar a sala sozinho.
- **O chão raso cheio nunca passa de 30% da sala** *(conta: 11%, 29%, 19%, 21% e 17%)*. Quem não quiser água tem onde lutar.
- **Ninguém preso.** Só a sala 1 tem gente atrás de um fundo, e a regra é a do fardo: dormem até o chão abrir; se um tiro os acordar antes, a comporta **gira sozinha**. Ninguém entra para trás de um fundo cheio.
- Ele cai: a sala recomeça com a água onde estava.
- 20 s sem inimigo acordado e com comporta por girar: a seta e a frase apontam a roda.

### 9.3 As salas

Mesmo terreno: 32 × 124 m, portas, bocas, passagens, 6 ordens, 2 lados, listas A e B. **Conferido por script** nas cinco: com o fundo cheio não se chega ao outro lado; vazio, chega-se a tudo; peças até 2% do chão; portas com 2 m livres; o meio de cada grupo fica a 2,2 m ou mais de qualquer peça.

Plantas: 1 letra = 1 m, norte em cima, câmera do sul. `~` raso cheio ao começar, `,` raso vazio, `W` fundo cheio, `G` comporta de uma vez, `R` roda que vai e volta, `1 2 3` grupos que dormem, `x y z` braseiros pela ordem, `X` chefe, `i b s c l` esteio, barril, saco, caixote, lenha, `< >` bocas.

**Sala 1, Tanque da Entrada (limpar) e lugar do meio, Três Comportas (abrir)**
```text
                              #####    #################
                              #i......................i#
#################    #####    #........................#
#........................#    #........................#
#........................#    #WWWWWWWWWWWWWWWWWWWWWWWW#
#i.......................#    #WWWWWWWWWWWWWWWWWWWWWWWW#
#.....1.........2........#    #WWWWWWWWWWWWWWWWWWWWWWWW#
#........................#    #,,,,,,,..,,,,,,..,,,,,,,#
#.......................i#    <,,,,,,,..,,,,,,..,,,,,,,>
#..,,,,,,,,,,,,,,,,,,,,..#    <,,,,,,,..,,,,,,..,,,,,,,>
#..,,,,,,,,,,,,,,,,,,,,..#    <,,,,,,,..,,,1,,..,,,,,,,>
#..,,,,,,,,,,,,,,,,,,,,..#    #,,,,,,,..,,,,,,..,,,,,,,#
#..,,,,,,,,,,,,,,,,,,,,..#    #,,,,,,,..,,,,,,..,,,,,,,#
#........................#    #,,,,,,,..,,,,,,..,,,,,,,#
#WWWWWWWWWWWWWWWWWWWWWWWW#    #...G........G........G..#
#WWWWWWWWWWWWWWWWWWWWWWWW#    #........................#
#................G.......#    #........................#
#........................#    #........................#
#.......................c#    #b......................s#
#bb......................#    #################    #####
```
**Lugares do meio: Os Três Braseiros (apagar) e A Maré (limpar)**
```text
#################    #####    #####    #################
#......l.................#    #........................#
#i...........1...........#    #...,,,,,,,,,,,,,,,,,,...#
#........................#    #i..,,,,,,,,,,,,,,,,,,..i#
#........................#    #...,,,,2,,,,,,,,,3,,,...#
#.~~~~~~~~~....,,,,,,,,,.#    #...,,,,,,,,,,,,,,,,,,...#
#.~~~~~~~~~....,,,,,,,,,.#    #...,,,,,,,,,,,,,,,,,,...#
#.~~~~~~~~~....,,,,z,,,,.#    #........................#
<.~~~~~~~~~....,,,,,,,,,.>    <........................>
<.~~~~y~~~~..R.,,,,,,,,,.>    <.........1..............>
<.~~~~~~~~~....,,,,,,,,,.>    <........................>
#.~~~~~~~~~....,,,,,,,,,.#    #........................#
#.~~~~~~~~~....,,,,x,,,,.#    #...~~~~~~~~~~~~~~~~~~...#
#.~~~~~~~~~....,,,,,,,,,.#    #...~~~~~~~~~~~~~~~~~~...#
#.~~~~~~~~~....,,,,,,,,,.#    #...~~~~~~~~~~~~~~~~~~..c#
#........................#    #...~~~~~~~~~~~~~~~~~~...#
#........................#    #...~~~~~~~~~~~~~~~~~~...#
#.......................i#    #........................#
#b.......................#    #b.......................#
#####    #################    #################    #####
```
**Sala 5, Cisterna do Almotacé**
```text
##########################
#........b.......c.......#
#i......................i#
#........................#
#............R...........#
#........................#
#.~~~~~~~~~....,,,,,,,,,.#
#.~~~~~~~~~....,,,,,,,,,.#
#.~~~~~~~~~....,,,,,,,,,.#
#.~~~~~~~~~..X.,,,,,,,,,.#
#.~~~~~~~~~....,,,,,,,,,.#
#.~~~~~~~~~....,,,,,,,,,.#
<.~~~~~~~~~....,,,,,,,,,.>
<.~~~~~~~~~....,,,,,,,,,.>
<.~~~~~~~~~....,,,,,,,,,.>
#.~~~~~~~~~....,,,,,,,,,.#
#.~~~~~~~~~....,,,,,,,,,.#
#............R...........#
#........................#
#........................#
#........................#
#........................#
#.......................s#
#####    #################
```

| Sala | Ensina | Tensão | Respiro | Dura *(estimativa)* |
|---|---|---|---|---|
| **Tanque da Entrada** | A água sai dali e vem para aqui; o ferro atola | Os dois grupos a atravessar o que esvaziou | A faixa da porta, até ele girar | 45 a 60 s |
| **Três Comportas** | A ordem conta: cada uma molha um sítio | A terceira, já com pouco chão seco | Entre uma e outra, o tempo que quiser | 75 a 95 s |
| **Os Três Braseiros** | Vai e volta | A água está onde o braseiro manda, não onde ele queria | Depois de cada um apagar | 75 a 95 s |
| **A Maré** | Mudar a luta de lado | A água a virar com um grupo em cima dele | A faixa do meio, sempre seca | 65 a 85 s |
| **Cisterna do Almotacé** | Nada de novo | A água a mudar a cada 10 s, no fim | Os 7 s em que ele está atolado | 40 a 70 s |

As três do meio trocam de ordem; nenhuma pede mais do que a sala 1 ensina.

**Tanque da Entrada.** Um fundo de parede a parede e, no meio do caminho dele, um raso vazio. Girar a comporta abre o chão aos dois grupos **e enche o raso onde ele estava**: ou recua para a beira e os recebe na água, ou luta com os pés nela. Depois, três vagas pela porta norte, com Milicianos.

**Três Comportas.** O fundo que tapa a saída tem três medidas de água. Cada comporta baixa uma, e manda-a para o **seu** tanque: o da boca oeste, o do meio ou o da boca este.
- Qualquer ordem. A água que lá fica já não sai: é a única sala em que se perde chão seco para sempre.
- **A decisão:** encher primeiro uma boca atrasa quem de lá vem; encher o meio primeiro parte a sala em dois corredores secos de 2 m.
- Ao girar cada uma entra um grupo; segue outro depois da 1ª e da 2ª. Com mais de 15 de pé, esperam na `fila`, como nos Tonéis: girar as três a correr não junta mais gente, só gasta o chão.
- À terceira, a água acaba de descer, o chão aparece e a porta vê-se. Abre quando cair quem entrou.

**Os Três Braseiros.** Dois tanques, uma roda, um braseiro aceso de cada vez, **sempre no tanque seco**.
- Apaga com **8 s** de água por cima, com a barra de `Eventos.andamento`. Tirar a água a meio só pausa: nada se perde.
- Com um aceso entra um grupo; aos 4 s de água, outro. Apagado, acende-se o seguinte, do outro lado.
- **A decisão:** a água que ajudava de um lado faz falta do outro. Pode ir e vir com a roda as vezes que quiser.
- No mínimo são 32 s *(conta)*, menos de metade da sala: quem é forte acaba mais cedo. É o que 8.11 pede que não se copie do Celeiro.

**A Maré.** Sem roda. A cada **14 s** a água passa de um tanque para o outro, com **3 s** de aviso. Dois grupos dormem no que enche primeiro: a primeira virada é contra eles. O relógio só corre com luta na sala e não fecha nada: quem o ignora vence na mesma, mais devagar.

**Elites:** como nas outras; uma por lugar do meio, no segundo grupo. Nos Tormentos, o que o Celeiro tiver.

### 9.4 O chefe: o Almotacé e o Cravo

Egas Lamoso (`almotace`) e Domingos (`cravo`), já no elenco, já juntos nas Ondas e em Pedralva. **Nenhum gesto novo.** Confirmado nos `.glb`: Egas tem `attack`, `attack_2`, `order`, `call_group`, `hit`, `alert`, `death`, parar, andar e correr; Domingos tem `attack`, `attack_2`, `hit`, `alert`, `death`, parar, andar e correr.

| Golpe | Como se vê | O quê |
|---|---|---|
| **Almotacé, balança** (`attack`) | Recua o braço; acerta aos 0,65 s ÷ 0,9 = **0,72 s** *(conta)* | O golpe dele, com a faixa no chão |
| **Almotacé, corrida** (`investe`) | Faixa no chão 0,9 s | 4 s sem ele por perto: até 10 m em linha reta. **Se entra num raso cheio, acaba ali** |
| **Almotacé, ordem** (`order`) | Braço no alto 1,1 s, com o círculo de sempre | Os seus batem mais seguido e 4 vão logo. **Aqui também muda a água** |
| **Almotacé, chamado** (`call_group`) | Aos 66% e aos 33% | 6 `corrida` pelas bocas, duas vezes no máximo |
| **Cravo, tenaz** (`attack`, depois `attack_2`) | Segura 0,25 s antes de bater | A segunda só vem se a primeira pega |

A pedra na corrente (`attack_2` de Egas) existe no boneco e o jogo **não a usa**. Fica para depois: aqui já há bastante que aprender.

**O truque: o ferro atola.** Dois tanques, duas rodas que fazem o mesmo, uma a sul e outra a norte. Um dos dois que fique **0,8 s** num raso cheio atola: anda a metade e está **descoberto 7 s**, a levar o dobro. Outra vez só **18 s** depois de ter começado. Cada um tem o seu relógio. *(Mudou ao medir, ver 9.12: a água que **ele** lhes leva vale mais, e não espera pelo relógio.)*
- **Duas maneiras:** levá-lo à água (ele vem sempre atrás) ou levar a água a ele. Não é pontaria: o tanque tem 8 × 11 m e fica cheio até alguém girar a roda. Foi a falha da pipa *(medido: 12%)*.
- **O convite vê-se:** com o Almotacé no tanque seco e pronto a atolar, a roda mais perto acende o feixe, e a frase diz "Ele está no seco: gire a roda".

**Três fases, e quem manda na água**

| Vida do Almotacé | A água | Sinal | O que pede |
|---|---|---|---|
| **100 a 66%** | Só ele, o jogador, a muda | O feixe na roda | Aprender que o ferro atola |
| **66 a 33%** | A cada **16 s** o Almotacé ordena, e a água vai para o tanque **onde o jogador está**, ou o mais perto dele | Braço no alto 1,1 s, depois o aviso de 1,2 s: **2,3 s** | Sair pelo lado de lá: quem o persegue entra na água que o próprio mandou vir |
| **33% a 0** | A ordem vem a cada **10 s** | O mesmo | Escolher o lado depressa: a roda também descansa 6 s entre voltas |

- Do meio do tanque à beira são 4 m: **1,2 s** a correr *(conta)*. Quem olha para o braço nunca é apanhado.
- Se a água já está do lado dele, a ordem é só ordem.
- **Caindo um**, o outro bate mais seguido (`ao_cair_um`, já existe). Matar o Cravo primeiro tira o par; matar o Almotacé primeiro acaba com a água a mudar sozinha. A escolha é dele.
- **Quem luta de longe:** fica do outro lado de um tanque cheio; a corrida dele para na água e atola-o.
- Acaba com os dois, a guarda e os chamados no chão. Se sobrar o Cravo, a seta aponta para ele. O relógio conta até o Almotacé cair.
- A água **não enche a barra de atordoar** dos chefes: a Lentidão enche-a *(visto)*, e com 6 s de água seriam dois prêmios de uma vez.

**Vida** *(conta, nível 10, força 3)*: Almotacé 60 × 8 × 3,4 × 1,51 = 2.460; Cravo 330 × 0,65 × 3,4 × 1,51 = 1.100. Juntos **3.560**, a 57 por segundo *(medido nas Adegas)*: **62 s** sem usar a água; com duas vezes atolado, **49 s**. No nível 12 deve sair um pouco mais curto: mede-se no passo 8. O dano a mais são 800, **22%** do total. **Alvo: 40 a 70 s.** Nos Tormentos, a mesma descida que o Celeiro tiver.

### 9.5 Números de partida

| Sala | Gente | Para comparar *(medido)* |
|---|---|---|
| Tanque | 58 | Rampa: 82 em 54 s |
| Três Comportas | 66 | Tonéis: 84 em 86 s |
| Braseiros | 70, e 32 s no mínimo | Chaves: 73 em 89 s |
| Maré | 66 | Ladeira: 106 em 87 s |
| Cisterna | 14 a 26 | Cepo: 22 em 60 s |
| **Total** | **perto de 285** | 367 |

- **Tempo** *(estimativa)*: 5 min 10 s a 6 min 45 s de luta, mais 20 a 30 s de passagens: **6 a 7 min** no Normal.
- **Experiência:** a parte dos comuns começa na do Celeiro, que tem a mesma gente, e acerta-se para as quatro darem o mesmo: perto de 1.500 no Normal.
- **Laços com limite:** roda a cada 6 s, atolar a cada 18 s, 2 chamados, 5 grupos nas Comportas, 6 nos Braseiros.

**O risco desta é sair fácil:** a água só ajuda quem a usa bem, e nada do lugar fere.

| Saiu | Mexe-se em, por esta ordem | Não se mexe em |
|---|---|---|
| Menos de 20% com queda | 1. Lentidão de 35% para 25%. 2. Duas pessoas a mais por vaga. 3. Maré a cada 11 s | Passo dele na água; vida dos comuns |
| Mais de 35% | 1. Uma vaga a menos na sala das quedas. 2. Ordem do fim de 10 para 13 s. 3. Vida dos dois | Aviso da água |
| Água abaixo de 15% do dano ao chefe | Descoberto de 7 para 9 s | Vezes do dano |
| Água acima de 25% | Outra vez aos 22 s, e não aos 18 | – |
| Menos de 6 min | Uma vaga no Tanque, outra na Maré | – |
| Mais de 10 min | Braseiro com 6 s; um `seguem` a menos nas Comportas | – |

### 9.6 Prêmio: o poder que falta

**Poder que falta** = um que ele já pode ter (`abre_o_poder`: o nível já abre a habilidade, ou já viu a arma) e que não está no Livro, no corpo, na bolsa nem no baú (`ja_tem_o_poder`). As duas contas já existem. Hoje são 23 poderes.

| | Galeria | Adegas | Celeiro | **Cisterna** |
|---|---|---|---|---|
| Ele escolhe | Peça de ataque | Peça de defesa | O encaixe | **O poder** |
| A Lendária | 1 de 3 | 1 de 3 | 1 de 2 | **1 de 3, todos novos** |
| Quando | 1ª e a cada 3 | Igual | 1ª e a cada 4 | **1ª e a cada 3** |
| A Rara de cada vitória | Do lado do chefe | Do lado do chefe | Do encaixe mais fraco | **De um encaixe cuja peça não traz poder**; se todas trazem, do mais fraco |
| Para quem | Falta-me força | Falta-me corpo | Tenho uma peça má | **Quero experimentar outra build** |

- **Porque é diferente:** as outras também preferem poderes novos, mas dão quase só do que a barra já usa. Aqui **um** serve à barra de agora e **dois** são de habilidades que ele não usa: é a porta para mudar de build.
- **Entra logo no Livro**, com a força da peça, **sem gastar a peça**. Hoje isso pede desmanchá-la. O que ele escolheu deixa de faltar, mesmo que venda a peça.
- **E a Rara serve para isso:** um poder do Livro grava-se numa Rara.

**Quando falta pouco, ou nada**

| Faltam | O que aparece |
|---|---|
| 3 ou mais | Três que faltam, de encaixes diferentes |
| 1 ou 2 | Esses, e o resto são os **mais fracos que ele tem**, em peça nova, com **20 pontos a mais** do que o melhor que ele tem daquele poder (até 100). Peça e Livro ficam iguais |
| Nenhum dos abertos | Os três mais fracos, da mesma maneira |
| Nenhum, e todos a 100 | 1 de 3 de qualquer lado, como no baú das Ondas, e 12 Ferro |

- **O que ele ainda não pode usar não aparece** nem conta como falta: hoje, só o poder que pede um Tenebrário, se ele nunca viu nenhum. A folha de Missões diz "Faltam 4 poderes".
- O teto de dano não sobe: nenhum poder passa de 100, que é o que se simulou.

**Como alterna:** a escolha da melhor masmorra em Missões continua pela Lendária mais perto. Só muda o empate: **faltando poderes, ganha a Cisterna; não faltando nenhum, perde-o.** É a única que se acaba. Quem tem os 23 volta às outras três, e aqui só vem pela Lendária mais perto ou por gosto.

**Em toque:** as duas telas de hoje, Firmar e depois "Leve uma das três". O cartão destaca o **nome do poder** e o que ele faz; por baixo, a peça, e "Serve agora" ou "Dorme sem Sopro na barra" (`porque_dorme`, já existe). Título: "Três poderes que você não tem". Fechar o jogo e abrir volta à mesma tela com as mesmas três.

### 9.7 O que é dado e o que é código

**Só dados:** a entrada `cisterna` em `livro/dados/comum/jogo/masmorras.json`, e daí para `projeto/dados/`, com a `planta` da Galeria copiada; cinco paletas `galeria_<id>` em `locais.json`, partindo da `galeria_poco`, sem verde; `descarga` em `elementos.json`.

**Código que muda** (as outras três têm de ficar iguais):

| Onde | O quê |
|---|---|
| `galeria.gd` | `_por_as_aguas`: o fundo é uma tranqueira baixa, pelo caminho de `_por_os_fardos`; beiras e riscos assentes nos blocos. Atenção: `aguas` já é o nome das poças pintadas; aqui o campo chama-se `tanques` na sala |
| `sorte_da_masmorra.gd` | `_virar` vira também `aguas.tanques[].caixa`, `aguas.comportas[].em` e `braseiros.onde`. Na caixa, trocar o sinal **e** a ordem dos dois x |
| `sala_da_masmorra.gd` | Três linhas no `match`; a água ao lado de pipas e fardos; `prende`, `_vagas_podem` e `por_abrir` perguntam aos fardos **ou** à água |
| `masmorra.gd`, `jornada.gd` | `golpe_no_vazio` chama também a roda. **`abalar` não**. O passo do chão é 1 fora daqui |
| `frade.gd`, `lacaio.gd` | `velocidade` × o passo do chão onde se está, no sítio em que já se calcula |
| `campones.gd`, `estados.gd` | `molhar(segundos)`; passo do chão para quem é chefe, sem passar por `por_estado`; a corrida que acaba na água |
| `luta.gd`, `elites.gd` | A Descarga; apagar o chão que arde |
| `despojos.gd`, `premios.gd`, `metas.gd` | `Premios.do_que_falta(...)`, a Rara sem poder, o Livro, o empate |
| `escolha.gd`, `textos_da_masmorra.gd` | O cartão com o poder em destaque; o título |
| `piloto.gd`, `medir_masmorra.gd` | O que está em 9.9 |

**Código novo:** `agua_da_masmorra.gd` (a regra inteira: tanques, comportas, quem está dentro), `agua_a_vista.gd` (o desenho), `sala_das_comportas.gd`, `sala_dos_braseiros.gd`, `sala_da_cisterna.gd` (herda de `SalaDaAdega`, que já põe a dupla). A Maré é a sala de base com `a_cada_s`.

**A água tem de ser barata.** Aqui manda a máquina:
- **Opaca.** Uma lâmina a **10 cm** do chão esconde os pés, e é isso que se lê como "dentro de água". Sem transparência não há camada por cima de camada; sem reflexo, sem ler o ecrã nem a profundidade. A cor vem de duas leituras de uma imagem de ruído que já cá está, e a espuma da distância à beira, como no rio (`agua.gdshader`).
- **Porquê 10 cm:** os avisos de golpe puxam 24 cm para a câmera e os feixes 20, que a 42 graus valem 16 e 13 cm de altura *(conta)*. Com 10 cm de água, continuam **por cima** dela. Mais alta, tapava os avisos: isso não pode acontecer.
- **Encher e vazar** é a lâmina a subir do chão, e não uma onda de malha. O fundo é a mesma, a 30 cm, mais escura, dentro de uma beira de 35; baixa em três degraus na sala das Comportas. Nada se cava: o chão é plano.
- **Uma `MultiMesh`** para todas as lâminas, outra para as comportas, outra para as rodas, uma para os braseiros e uma para as chamas; o risco que acende é do mesmo sombreador. **Até 6 desenhos a mais por sala**, 3 mil triângulos.

**Cuidados, vistos no código:**
- `por_estado("lentidao")` num chefe enche a barra de atordoar. Por isso o caminho à parte.
- Fogo em quem está Lento apaga a Lentidão. A água volta a pô-la: renovar a cada 0,25 s, como o vinho, não a cada quadro.
- `apressar` muda a velocidade para sempre: não serve para a água.
- `jeito_capataz` só ordena com **dois** à volta. Com a guarda caída não havia mais ordens, nem água: nesta sala é a sala que chama `mandar()`, e o jeito não ordena por si.
- `Masmorra` e as salas guardam-se por referência fraca; a água faz igual.
- Corpos e peças caídas num raso: o corpo tem mais de 10 cm e vê-se; a peça pequena tem de subir à lâmina.
- A lâmina é um sombreador novo: entra no `aquecimento.gd`, senão a primeira enchente prende um quadro.

**Save:** nada muda de versão. Um poder no Livro e uma escolha por fazer já se guardam.

**Cenário, tudo por código, nenhuma imagem:** comporta, roda e beira, de `Pedreiro`; braseiro, o do carro, no chão. Paredes `r_cantaria`, chão `laje`. Um som novo, água a correr, feito por `sons.py`; a roda usa `mo_passa`. **Página: até 0,05 MB a mais** *(estimativa)*.

### 9.8 Dados das salas

As cinco, prontas a copiar. `caixa`: [x de, avanço de, x até, avanço até]; `leva`: [de que tanque, para qual]; `atras` = os grupos que esperam por esse fundo; `em` da comporta é o meio dela.
```json
"salas": [
{"id": "tanque", "nome": "Tanque da Entrada", "largura": 24, "lado": 1, "bocas": false, "piso": "laje", "objetivo": "limpar", "diz": "Limpe a sala", "raio_dos_grupos_m": 2.0, "grupos": [["ceifa", 10, -6.5, 13], ["feira", 12, 3, 13.2]], "vagas": [["milicia", 12], ["carroca", 12], ["milicia", 12]], "aguas": {"vagas_esperam": true, "tanques": [{"caixa": [-12, 4, 12, 6.2], "fundo": true, "cheio": true, "atras": [0, 1]}, {"caixa": [-9.5, 6.8, 9.5, 10.6]}], "comportas": [{"em": [4.5, 3.2], "leva": [0, 1], "uma_vez": true}]}, "lista_b": {"grupos": [["feira", 12, -6.5, 13], ["ceifa", 10, 3, 13.2]], "vagas": [["romaria", 12], ["milicia", 12], ["milicia", 12]]}, "pecas": [["esteio", -11.2, 14.6, 0.45, 0.3, 0.1, 2.2], ["esteio", 11.2, 11, 0.45, 0.3, 1.5, 2.2], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8], ["barril", -10.5, 0.7, 0.32, 0.32, 0, 0.8], ["caixote", 11.1, 1, 0.4, 0.4, 0.4, 1]]},
{"id": "comportas", "nome": "Três Comportas", "largura": 24, "lado": -1, "bocas": true, "piso": "laje", "objetivo": "abrir", "diz": "Abra as três comportas", "grupos": [["feira", 10, 0, 8.6]], "aguas": {"tanques": [{"caixa": [-12, 12.3, 12, 14.5], "fundo": true, "cheio": true}, {"caixa": [-12, 5.5, -5, 11.7]}, {"caixa": [-3, 5.5, 3, 11.7]}, {"caixa": [5, 5.5, 12, 11.7]}], "comportas": [{"em": [-8.5, 4.4], "leva": [0, 1], "uma_vez": true}, {"em": [0, 4.4], "leva": [0, 2], "uma_vez": true}, {"em": [9.2, 4.4], "leva": [0, 3], "uma_vez": true}], "com": [["milicia", 10], ["romaria", 10], ["milicia", 12]], "seguem": [["carroca", 12], ["feira", 12]]}, "lista_b": {"grupos": [["ceifa", 10, 0, 8.6]], "aguas": {"com": [["carroca", 10], ["milicia", 10], ["milicia", 12]], "seguem": [["milicia", 12], ["romaria", 12]]}}, "pecas": [["esteio", -11.2, 17.3, 0.45, 0.3, 0, 2.2], ["esteio", 11.2, 17.3, 0.45, 0.3, 0, 2.2], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8], ["saco", 11.3, 0.8, 0.28, 0.28, 0.4, 0.6]]},
{"id": "braseiros", "nome": "Os Três Braseiros", "largura": 24, "lado": 1, "bocas": true, "piso": "laje", "objetivo": "apagar", "diz": "Leve a água ao braseiro", "raio_dos_grupos_m": 1.9, "grupos": [["ceifa", 10, 0, 16]], "aguas": {"tanques": [{"caixa": [-10.5, 4, -2.5, 14], "cheio": true}, {"caixa": [2.5, 4, 10.5, 14]}], "comportas": [{"em": [0, 9], "leva": [0, 1]}]}, "braseiros": {"onde": [[6.5, 6.5], [-6.5, 9], [6.5, 11.5]], "apaga_s": 8, "com": [["milicia", 10], ["feira", 10], ["romaria", 10]], "seguem": [["milicia", 10], ["carroca", 10], ["milicia", 10]]}, "lista_b": {"grupos": [["feira", 10, 0, 16]], "braseiros": {"com": [["carroca", 10], ["milicia", 10], ["feira", 10]], "seguem": [["romaria", 10], ["milicia", 10], ["carroca", 10]]}}, "pecas": [["esteio", -11.4, 16.9, 0.45, 0.3, 0, 2.2], ["esteio", 11.4, 1, 0.45, 0.3, 0, 2.2], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8], ["lenha", -6, 17.3, 1, 0.5, 0, 1]]},
{"id": "mare", "nome": "A Maré", "largura": 24, "lado": -1, "bocas": true, "piso": "laje", "objetivo": "limpar", "diz": "A água muda de lado", "raio_dos_grupos_m": 2.2, "grupos": [["milicia", 10, -3, 9.5], ["feira", 10, -5, 14.5], ["ceifa", 10, 5, 14.5]], "vagas": [["romaria", 12], ["milicia", 12], ["carroca", 12]], "aguas": {"tanques": [{"caixa": [-9, 2, 9, 7], "cheio": true}, {"caixa": [-9, 12, 9, 17]}], "comportas": [{"em": [0, 7.5], "leva": [0, 1], "a_cada_s": 14, "aviso_s": 3, "so_ela": true}]}, "lista_b": {"grupos": [["romaria", 10, -3, 9.5], ["ceifa", 10, -5, 14.5], ["feira", 10, 5, 14.5]], "vagas": [["milicia", 12], ["carroca", 12], ["milicia", 12]]}, "pecas": [["esteio", -11.2, 15, 0.45, 0.3, 1.5, 2.2], ["esteio", 11.2, 15, 0.45, 0.3, 1.5, 2.2], ["barril", -11.3, 0.8, 0.32, 0.32, 0, 0.8], ["caixote", 11.1, 4, 0.4, 0.4, 0.4, 1]]},
{"id": "cisterna", "nome": "Cisterna do Almotacé", "largura": 24, "lado": 1, "bocas": true, "piso": "laje", "objetivo": "chefe_da_cisterna", "diz": "Ponha o Almotacé na água", "raio_dos_grupos_m": 2.2, "grupos": [], "chefe": {"quem": "almotace", "em": [0, 13], "vida_vezes": {"normal": 3.4}, "ajudantes": ["milicia", 12], "chama": ["corrida", 6]}, "ordem_de_agua": {"desde_vida": 0.66, "a_cada_s": 16, "no_fim_com_vida": 0.33, "no_fim_a_cada_s": 10}, "aguas": {"tanques": [{"caixa": [-10.5, 6, -2.5, 17], "cheio": true}, {"caixa": [2.5, 6, 10.5, 17]}], "comportas": [{"em": [0, 5], "leva": [0, 1]}, {"em": [0, 18], "leva": [0, 1]}]}, "lista_b": {"chefe": {"ajudantes": ["carroca", 10]}}, "pecas": [["esteio", -11.3, 20.8, 0.45, 0.3, 0, 2.4], ["esteio", 11.3, 20.8, 0.45, 0.3, 0, 2.4], ["barril", -4, 21.3, 0.32, 0.32, 0, 0.8], ["caixote", 4.2, 21.2, 0.4, 0.4, 0.5, 1], ["saco", 11.2, 0.9, 0.28, 0.28, 0, 0.6]]}
]
```
`vida_vezes` só traz o Normal: **os três Tormentos escrevem-se no passo 5**, com a mesma proporção que a chefe do Celeiro tiver nesse dia. Sem isso valem 3,4, e é duro demais.

O resto da entrada `cisterna` (`planta`: copiar a da `galeria`; `regra`: copiar a do `celeiro` no dia):
```json
"nome": "Cisterna de Pedralva", "botao": "Cisterna", "artigo": "a", "de": "da cisterna", "em": "na cisterna",
"venceu": "A cisterna é sua", "vencida": "Cisterna vencida", "resta": "No Arraial, ainda por fazer",
"lugar": "arraial_da_vigia", "nivel": 12, "espera_pelo_lugar": true,
"boca": {"c": [7.2, 6.4], "giro": 0, "frente_m": 2.3, "alcance_m": 2.6},
"chefe": "o Almotacé e o Cravo", "da": "um poder que falta", "promete": "1 Lendária, com um poder que você não tem",
"parede": {"material": "r_cantaria", "cor": [0.36, 0.38, 0.40]},
"premio": {"lendaria": {"a_cada": 3, "poder": "falta", "escolhe_1_de": 3, "servem_ja": 1, "repetido_mais": 20}, "peca_em": "sem_poder"},
"agua": {
 "alto_m": 0.10, "fundo_alto_m": 0.30, "empurra_s": 0.25, "encosta_m": 0.45, "meia": [0.7, 0.35],
 "aviso_s": 1.2, "enche_s": 1.5, "descansa_s": 6, "lembra_s": 20, "renova_s": 0.25,
 "lento": 0.35, "lento_ferro": 0.5, "ele_lento": 0.2, "lacaio_lento": 0.2,
 "atola": {"quem": ["almotace", "cravo"], "dentro_s": 0.8, "expoe_s": 7, "expoe_vezes": 2, "outra_vez_s": 18}
}
```
Em `elementos.json`: `"descarga": {"saltos": 2, "a_m": 4, "parte": 0.3, "a_cada_s": 1}`.

### 9.9 Passos de construção

Cada um acaba com `testar.py` sem falha e as outras três masmorras a passar nos seus testes.

1. **A água, só com o Tanque.** Entrada `cisterna`, boca, um fundo, um raso, uma comporta. Fotos no celular com 24 e 40 de pé, avisos de golpe por cima da água, e conta de desenhos. **Se não se lê quem está dentro, ou se tapa um aviso, para-se aqui.**
2. **A roda que vai e volta**, com a Maré (a sala gira) e os Braseiros (ele gira).
3. **Três Comportas.**
4. **Elementos:** Molhado, Descarga, apagar o chão das elites.
5. **O Almotacé e o Cravo**, primeiro só a fase 1, depois a ordem que muda a água; e a vida nos Tormentos.
6. **Baú:** o poder que falta, o Livro, a Rara sem poder, os quatro casos de 9.6. **Joga-se inteira: o usuário joga aqui.**
7. **Missões, Mapa, paletas, som, regras da vez, listas B.**
8. **Medir e ajustar**, pela ordem de 9.5. Até três rodadas.

**O piloto aprende:** girar a roda quando há três ou mais no tanque seco e ele está fora; não lutar dentro de água; levar a água ao braseiro; escolher a ordem das comportas, à sorte ou por pedido (`--comportas=0,2,1`); atrair o Almotacé. E uma opção para **não** usar a água no chefe.

### 9.10 Está pronta quando

Piloto: quatro árvores, seis sementes, 24 partidas por faixa; níveis 12 Normal, 14 T1, 20 T2, 26 T3, com a regra da vez sorteada.

1. Da porta ao baú, mediana de **6 a 10 min** em todas as faixas, e ao menos 20 das 24 partidas lá dentro.
2. Acabam **24 de 24**; entre **20% e 35%** têm queda em todas as faixas; nenhuma sala faz mais de metade das quedas da faixa, com ao menos 10 para contar.
3. O Almotacé cai em **40 a 70 s** (mediana de cada faixa).
4. **A água vale perto de 20%:** do dano aos dois chefes, entre **15% e 25%** é o que levaram a mais por estarem atolados; e sem a usar a luta demora ao menos 15% mais. 64 lutas de cada, mesmas sementes, no Normal e no T2.
5. **Não é sorte:** das vezes em que o piloto gira a roda com o Almotacé no tanque seco e pronto a atolar, atola em **7 de 10**. E sem nunca usar a água, a dupla também cai.
6. **A água muda a luta:** quem gira as rodas perde ao menos 15% menos vida por sala do que quem luta sempre no seco, nos Braseiros e no Tanque.
7. Nas Comportas, nenhuma ordem é a mais rápida nas quatro árvores por mais de 20%.
8. **200 sementes** sem luta: há caminho da porta a tudo depois de abrir; ninguém dorme dentro de peça, fundo ou raso cheio. As 36 combinações, com A e B, jogam-se até ao fim com teto de 40, 24 e 14.
9. **Ninguém preso:** em 24 partidas, ninguém acordado fica mais de 10 s atrás de um fundo; nenhum fundo fecha; cem voltas de roda com gente em cima, e ninguém perde vida nem muda de sítio por causa da água.
10. A **classe de prova** (sem lacaios nem corpos, com habilidades) acaba as cinco salas: com golpe de perto, com golpe de longe, e com todo o dano de **fogo**. Os três tempos medianos ficam a menos de 30% uns dos outros.
11. Um herói que começa a andar com o braço do Almotacé no ar sai do tanque antes de encher, em 20 de 20, de qualquer ponto dele.
12. **O prêmio:** nos quatro casos de 9.6, com 200 sorteios de cada, nunca sai um poder por abrir, e com 3 ou mais a faltar nunca um que ele já tem; o escolhido fica no Livro; fechar e reabrir paga **uma vez só**.
13. As outras três não mudaram: mesmos testes, e tempo por sala dentro da faixa medida. `assinatura()` do vale igual.
14. Com 40 de pé: até **120 desenhos** (o teto é 150), 180 mil triângulos (250 mil) e 145 MB de vídeo (155). Página com **até 0,05 MB** a mais, e dentro do teto dela. Nenhum quadro acima de 50 ms ao encher. Em celular fraco, um tanque cheio custa até **1 ms** por quadro a mais do que vazio.
15. Fotos num ecrã de 6 polegadas com 24 e 40 de pé: vê-se ele, quem está na água, a roda e para onde vai o risco. Com um aviso de golpe em cima de um tanque cheio, o aviso lê-se inteiro.
16. **O que manda:** o usuário gira uma roda de propósito para pôr gente na água, sem ninguém lhe dizer.

### 9.11 Riscos

| Risco | Como se vê | O que se faz |
|---|---|---|
| **Não se percebe quem está na água** | Fotos do passo 1 | Anel de espuma nos pés de quem está dentro, na mesma `MultiMesh`. Nunca subir a lâmina |
| **Fica fácil para quem bate de longe** | Perde menos de metade da vida que perde quem bate de perto | Lentidão a 25%; depois, mais quem atira nas salas com tanque entre ele e as bocas |
| Não fazer nada com a água é igual | Critério 6 | Lentidão a 45%, antes de pôr a água a ferir |
| Lutar devagar aborrece | O usuário evita os tanques, ou suspira | Passo dele de 20% para 10% |
| A água a mudar sozinha no chefe parece injusta | Quedas até 3 s depois de uma ordem | Mais 0,6 s de aviso; depois, só uma ordem em cada duas |
| Gelar e Descarga passam do teto de dano | Uma árvore de frio ou raio 25% mais rápida que as outras, só aqui | Saltos de 2 para 1; o gelo já tem descanso de 6 s |
| Três Comportas sem volta deixam quem vive do fogo sem chão | Critério 10 | Tanque do meio com 4 m, e não 6 |
| A boca cai em cima de uma árvore, ou o Arraial acorda | Foto e teste do passo 1 | `c` mais 1 a 2 m para sul ou para o lado do caminho, no mesmo lugar |
| O prêmio acaba com os 23 poderes | O usuário deixa de lá ir | Está certo: é a masmorra que se acaba. Poder novo no livro reabre-a |
| Duas mecânicas de tapar chão (fardo e fundo) a divergir | Um teste do Celeiro falha no passo 1 | Parar aí: a base comum sai antes de seguir |

**Pedido opcional ao Estúdio de Personagens:** um gesto de "pés presos" para Egas e Domingos (`encomendas.md`, K). Até lá, atolado vê-se pelo passo a metade e pelo sinal de descoberto que já existe. Nada espera por ele.

### 9.12 Como ficou (aberta ao jogador; falta parte do que 9.10 pede)

Joga-se inteira, da boca ao baú, e está no Mapa, em Missões e no Arraial do nível 12 em diante. O som entra por outro ramo.

**Ao abrir** *(passo 7, 2027-01-02)*

| O quê | Ficou | Porquê |
|---|---|---|
| Missões | Até haver vitória nela, ganha o empate e é a folha que se vê: "1 Lendária: poder que você não tem" | Regra de 9.6. A frase de antes partia-se e deixava "tem" sozinho numa linha |
| Mapa | O nome de Pedralva passou 22 pontos para a direita | Tapava metade da marca da Cisterna |
| Paletas | As cinco mais frias (Comportas, Braseiros, Maré e chefe mudaram; o Tanque ficou). Água em 206 a 212 graus de matiz nas cinco | Nos Braseiros e no chefe a luz de vela punha-a verde |
| Musgo | 0 nas cinco salas, lodo das beiras em ardósia, e laje molhada ao pé das paredes altas | Era verde-azeitona, e o verde é a cor dele |
| Pedra solta | A sombra do aviso assenta à altura da água | Estava a 5 cm do chão e a água tem 10 |
| Regras da vez | **As três ficam.** 8 partidas de cada no Normal: pedra 6,1 min e 0 com queda; gente de mando 6,4 e 1; pressa 6,3 e 2 | Nenhuma prende, tapa ou alonga. A pedra é a mais mansa: ele sai dela, e quem está lento na água não |
| Jogo salvo | Mesma versão. Vitórias, partidas a meio, vale, regras das outras e contas da Lendária iguais antes e depois | Provado em `teste_jogo_salvo_antes_dela_abre_e_fica_igual` |
| Robô | Com a bolsa cheia queria ir ao mosteiro e ficava contra a parede, lá em baixo | `piloto_mundo.gd`; não era do jogo |

**Listas A e B, sala a sala** (12 lutas de cada, Normal 12, mesmas sementes, sem regra, antes de acertar as elites)

| | Tanque | Comportas | Braseiros | Maré | Chefe |
|---|---|---|---|---|---|
| A: mediana (s), com queda | 54, 0 | 104, 2 | 76, 1 | 70, 0 | 48, 0 |
| B: mediana (s), com queda | 54, 0 | 98, 1 | 64, 0 | 68, 0 | 54, 0 |

Nenhuma B é mais dura: ficaram como estavam no desenho.

**Normal acertado** (elites **1/2/2/2/1**, e a vida do Almotacé de 6,0 para **5,4**, que com a elite a luta passava dos 70 s)

| 24 partidas, quatro árvores, sementes 0 a 5, regra sorteada | Antes, 1/2/2/1/0 | 1/2/2/2/0 | **Ficou** |
|---|---|---|---|
| Acabam; com queda | 24; 7 (29%) | 24; 4 (17%) | **24; 8 (33%)** |
| Mediana, min (pior) | 6,3 (9,1) | 6,4 (9,2) | **6,7 (10,1)** |
| Chefe, mediana (s) | 57 | 54 | **55** (29 a 123) |
| Quedas por lugar | 0/3/6/1/0 | 0/3/2/0/0 | **0/4/3/2/1** |
| Experiência, mediana | 1533 | 1543 | **1547** |

- **Por sala:** Comportas 5 das 10 quedas, Maré 3, Braseiros 1, chefe 1.
- **2/2/2/2/1 deu 6 em 12 com queda** e duas delas na sala que ensina: não.
- **O Tormento 1 ficou em 0/2/1/2/0.** Com 0/1/2/2/0 foram 8 em 12 com queda, e 10 das 15 quedas mudaram do lugar 2 para o 3: outra conta, pior. Continua concentrado no lugar 2.
- **Peso:** com 24 e mais de 40 de pé, até 107 desenhos, 195 mil triângulos, 137 MB deitado e 142 ao alto; na tela de Firmar, 131 desenhos. Tetos: 150, 250 mil, 155.
- **Feio, por resolver:** com 40 de pé em cima do tanque, ele e o aro quase desaparecem; o braseiro por acender ou já apagado lê-se como um buraco preto na água; a beira sul das salas acaba em preto liso.
- **Não se voltou a medir** os Tormentos, o Fácil e o Difícil. A vida do Almotacé no Fácil é a do Normal, e desceu com ela.

**Diferente do desenho**

| O desenho dizia | Ficou | Porquê |
|---|---|---|
| Anel de espuma só se não se lesse quem está na água | Está sempre, em quem tem os pés num raso cheio | É o que se lê primeiro com 40 de pé, e não custa desenho: é a mesma malha repetida |
| Encher é a lâmina a subir do chão | A água corre pela laje a partir da roda, com espuma à frente, e recolhe para lá | Vê-se de onde vem e para onde vai. O fundo, sim, desce a direito, com as tábuas dele |
| Até 6 desenhos a mais | 4: água (com regos, beira que pisca e espuma), tábuas, rodas, lumes. Beiras, obra da comporta e taças são pedra assente nos blocos | A peça que não muda não precisa de desenho seu |
| Um risco para o tanque que vai encher | Nas rodas que vão e voltam há um rego para cada lado, e só o do próximo leva setas; nas de uma vez, só esse | O do fundo atravessava o raso onde se luta |
| Nada sobre o aro dele | O aro dele e o das elites sobe à altura da água | Estavam a 5 cm do chão: a água tapava-os |
| A Lentidão que já existe | Sem o gelo no chão nem o floco por cima de quem só tem os pés na água | Quarenta flocos tapavam a luta, e a água já o diz |
| Raso cheio | Atrasa e conta para o braseiro a partir de **meio** cheio | Com menos, a laje ainda está a descoberto em boa parte |
| Piso molhado no raso vazio | Seco | Molhado, lia-se como já cheio |
| Braseiro do carro | Taça larga e baixa, a 30 cm do chão | A lâmina tem 10 cm: numa taça alta a água não lhe chegava |
| – | `roda_alta_m` 1,42: a altura do feixe de convite | É número, está nos dados |
| Anda-se contra a roda como contra a candeia | Conta também ir a direito ao meio dela, e não só contra a face | Quem chegava pela quina escorregava ao longo dela e não a girava. Vale também para as candeias do Celeiro |
| Água opaca e escura | Azul frio, com um mínimo de luz própria, fio de espuma à beira toda e brilho que passa devagar | Com a luz dos Braseiros e das Comportas lia-se como laje molhada |
| Tanque: fundo a 5,6 m, raso de 12 × 3,4 m do lado de cá | Fundo de 4 a 6,2 m; raso de 19 × 3,8 m **logo do lado de lá**, entre ele e quem dorme (avanço 13) | Ninguém entrava na água: agora são 80 a 150 s somados por partida |
| A ordem leva a água ao tanque onde ele está, ou ao mais perto | Ao tanque onde ele está; se está cá fora, ela **muda de lado** na mesma | Encostado à beira de um tanque cheio, "o mais perto" já tinha água e a ordem não fazia nada |
| Ordem cortada a meio | Volta ao fim de 3 s (`cortada_s`) | Sem isso, um atordoamento dava 16 s de sossego |
| Convite só para o Almotacé | Caído ele, a frase e a roda chamam pelo Cravo | O que sobra também atola |
| Vida nos Tormentos por escrever | 3,4 / 2,1 / 2,2 / 1,85 / 1,55 | A proporção da Caseira. Por medir |
| Molhado "como já existe" | Dá-o a água a quem lá pisa; a **Descarga** salta 2 vezes, a 4 m, com 30%, e cada um só a leva de segundo a segundo | – |
| Chão das elites apaga-se | O círculo que a água alcança some, com vapor e som | – |
| Repetido com 20 pontos a mais | Se ele firmou esse poder antes de escolher, o da tela sobe com ele | Firma-se primeiro: ficava só 10 acima |
| Peça e Livro iguais | O Livro leva a força do que escolheu; **as peças velhas dele ficam como estavam** | É a peça nova que traz a força nova |
| "1 Lendária, com um poder que você não tem" | Sem nenhum a faltar, lê-se "um poder seu, mais forte" | Prometia o que já não dava |

**Base comum:** `TapaChao` (fardos e fundos: quem dorme atrás, encostar, tocar, acordar por cima, lembrar) e `EfeitoDeSala` (o desenho). O Celeiro passou a usá-las, e os testes dele não mudaram.

**Equilíbrio** *(2027-01-02, piloto, quatro árvores, regra sorteada. O que vale são estes números; os de 9.8 e a medida no fim são os de antes)*

| O quê | Antes | Ficou | Porquê |
|---|---|---|---|
| Vagas do Tanque e da Maré | 3 e 3 | 5 e 5 | Curta |
| Elites por lugar: Normal | 0/1/1/1/0, um poder | **1/2/2/1/0, dois poderes** (agora 1/2/2/2/1, ver em cima) | 1/2/2/2/0 deu 4 em 8; 1/1/2/2/0, 3 em 23 |
| T1 / T2 / T3 | 0/1/1/1/0; 0/0/1/1/0 do T2 em diante; um poder | **0/2/1/2/0 / 0/1/1/2/0 / 0/1/1/0/0, dois poderes** | – |
| Fácil e Difícil | como o Normal | 0/1/1/1/0, um poder, 24 em cena | – |
| Em cena no Normal | 24 | 32 | Como no Celeiro |
| Vida do Almotacé, N / D / T1 / T2 / T3 | 3,4 / 2,1 / 2,2 / 1,85 / 1,55 | 6,0 / 3,6 / 3,3 / 3,2 / 2,9 (Normal agora 5,4) | 37 s no Normal |
| Os comuns pagam | 34% | 25% | Mais gente |
| Rodas do chefe | a 5 e 18 m, fora dos tanques | **a 8 e 16,5 m, entre os tanques**, que ficam 50 cm mais perto | A volta era longa |
| Água que ele leva | Como o acaso: 7 s, o dobro, à espera dos 18 s | **14 s, 2,5 vezes, sem esperar pelo relógio, e apanha até 1,8 m da beira** | Ver em baixo. O acaso ficou igual |

| Partidas inteiras | 12 Fácil | 12 Normal | 12 Difícil | 14 T1 | 20 T2 | 26 T3 |
|---|---|---|---|---|---|---|
| Partidas, e acabam | 8, todas | 24, todas | 8, todas | 16, todas | 16, todas | 16, todas |
| Com queda | 0 | **7 (29%)** | 0 | **5 (31%)** | **3 (19%)** | **5 (31%)** |
| Mediana, min (pior) | 5,2 (6,4) | 6,3 (9,1) | 6,3 (7,8) | 8,0 (13,7) | 7,5 (12,4) | 9,1 (16,8) |
| Chefe, mediana (s) | 51 | 57 | 50 | 51 | 56 | 60 |
| Quedas por lugar, todas | 0 | 0/3/6/1/0 | 0 | 0/6/1/0/0 | 0/0/1/0/2 | 0/0/3/4/2 |
| Experiência, mediana | 1490 | 1533 | 1858 | 2072 | 2570 | 2853 |

- **Só o T3 foi medido inteiro com o número final de 2,5 vezes** (as outras com 2, e o T2 com vida 2,8 em vez de 3,2). Só o chefe, com os números finais, 16 lutas: T1 48 s, com queda em 2; T2 42 s (37 a 82), sem quedas. No Normal, 48 lutas: 52 s.
- **Porque a água não encurtava a luta:** a roda quase nunca apanhava ninguém (0,4 vezes por luta). Ele tinha de ir até ela, e quando a água chegava, 2 s depois, já o Almotacé vinha atrás dele, fora do tanque. E o piloto saía da água em vez de ir bater em quem lá atolava, e não preferia quem estava descoberto: **corrigido no piloto**, que agora também não faz a volta ao tanque, só gira a roda.
- **Agora compensa:** 48 lutas de cada, mesmas sementes, Normal: **53 s a usar a roda, 64 sem a procurar: 17% mais depressa** (medianas 52 e 63). Com 2 vezes em vez de 2,5 eram 11%. Quem não a procura não perdeu nada: atola-os por acaso como antes.
- **Passa do desenho:** o dano a mais por atolar é agora 36% de quem usa a roda, e 9.10 pedia 15 a 25%. Um não cabe com o outro: por acaso já são 20%.
- **Classe de prova** (o Necromante sem lacaios nem corpos, com habilidades, Normal): acaba as cinco salas, 4 de 4 com a Varinha e 4 de 4 com a Pá, mas em 19 e 17 min de mediana (pior 28 e 21) e com quedas em todas. Com todo o dano de fogo, por medir.
- **Falha por pouco:** T2 em 19% (com 0/2/2/2/0 eram 5 em 13, todas no lugar 3; com 0/2/1/2/0, 2 em 15). No Normal o lugar 3 faz 6 das 10 quedas; no T1 o lugar 2 faz 6 das 7.

**Medido antes do equilíbrio** *(piloto, árvore de mandar, nível 12, 3 cidades, Normal; 8 partidas inteiras e 16 lutas do chefe de cada maneira; a conta a sério é o passo 8)*

| Sala | Dura | Estimativa | Pior vida | Água |
|---|---|---|---|---|
| Tanque | 42 a 51 s | 45 a 60 | 39% | 78 a 153 s de gente dentro, somados |
| Três Comportas | 54 a 86 s | 75 a 95 | 25% | 142 a 336 s |
| Braseiros | 54 a 86 s | 75 a 95 | 25% | 3 a 4 voltas da roda |
| Maré | 54 a 86 s | 65 a 85 | 25% | 4 viradas |
| Cisterna | 31 a 70 s | 40 a 70 | 61% | atola 2,6 vezes, ele manda 1,4 |

As três do meio trocam de ordem: o tempo e a vida são os do conjunto.
- **Partida: 5 min 1 s a 5 min 31 s, sem nenhuma queda.** Curta e fácil, como 9.5 avisava: faltam-lhe as duas vagas.
- **Chefe: 37 s em média** (27 a 70), e em metade das lutas menos de 31. Abaixo do alvo de 40 a 70.
- **Dano a mais por atolar: 22%** nas partidas inteiras, 23% nas 16 lutas. Dentro dos 15 a 25 pedidos.

| 16 lutas do chefe | Média | Mediana | Dano a mais |
|---|---|---|---|
| A usar a água | 36 s | 30 s | 23% |
| Sem a procurar (atola por acaso) | 29 s | 28 s | 13% |
| Sem a procurar, e atolar não o descobre | 33 s | 32 s | 0 |

- **Usar a água não encurtava a luta do piloto** *(resolvido, ver acima)*. O que ganha em dano gasta a dar a volta ao tanque sem bater. O chefe tem pouca vida para isso se pagar: a ver no passo 8, com a vida dele e com os 7 s de descoberto.
- **Peso** (fotos com 24 e mais de 40 de pé): até 104 desenhos, 190 mil triângulos, 137 MB deitado e 142 ao alto. Tetos: 150, 250 mil, 155.
