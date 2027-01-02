# Masmorras

**Em uma frase:** o jogador atravessa cinco salas e derruba um chefe para firmar o poder Lendário que escolheu, enquanto a regra da vez muda a maneira de atravessar.

Desenho de 2027-01-01. Construídos os passos 1 a 3 e, no mesmo dia, o primeiro ajuste medido: onde há número com *(medido)*, é o do jogo. *(conta)* = calculado com os JSON de hoje; *(estimativa)* = palpite a medir; *(provado)* = visto no código. Onde choca com `builds.md` 4.3, `resistencia.md` 4.3 ou `locais.json` → `calabouco`, vale este.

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
- **Gente:** os grupos crescem com `gente_no_campo`, com o prêmio repartido. Em cena até 24; 32 do Tormento 2 em diante; nunca acima do teto do aparelho.

### A regra da vez
Na primeira visita não há nenhuma. Depois sai uma à sorte, nunca a mesma duas vezes seguidas; do Tormento 2 em diante, **duas**. Valem da primeira sala ao chefe.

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
- **Elites:** uma em cada lugar do meio (2, 3 e 4; do Tormento 2 em diante só 3 e 4), no segundo grupo da sala (no Poço, aos 20 s). Nenhuma na Boca nem na Forja: com uma na Forja, todas as quedas eram lá, e no lugar 2 fazia 20 das 28 quedas dos Tormentos 2 e 3 *(medido)*. `trazer_elite` com 1 poder; 2 do Tormento 2 em diante.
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

Uma por cidade vencida, com as mesmas salas em outra pedra, **um objetivo novo** e outro chefe, para cada uma ser a resposta a uma pergunta diferente.

| Ordem | Masmorra | Objetivo novo | Chefe e o que dá |
|---|---|---|---|
| 2 | **Adegas de Vilar** | Apanhar quem corre com a chave da porta (a chave nasce e acaba ali) | Estêvão e Constança (`estevao`): peças de **defesa** |
| 3 | **Celeiro do Casal** | Abrir caminho entre fardos a arder | A Caseira: Lendária de um **encaixe** à escolha |
| 4 | **Cisterna de Pedralva** | Abrir três comportas; a água baixa e mostra o caminho | Almotacé e Cravo (`almotace`): um **poder que falta**, à escolha entre 3 |

A segunda começa quando os critérios 1 a 10 passarem; o 11 não trava ninguém, só diz o que corrigir. Com duas abertas, a folha de Missões mostra a que tem a Lendária mais perto.

**Pedido opcional ao Estúdio de Personagens, sem pressa:** um chefe próprio de galeria, mineiro adulto, com golpe de picareta no chão. Nada espera por ele.

## 6. Riscos

| Risco | Como se vê | O que se faz |
|---|---|---|
| **O terreno à parte.** A `Jornada` tem uma região e um terreno só, e o herói, os lacaios e a Besta guardam o terreno em que nasceram *(provado)* | Passo 1: gente a atravessar paredes, ou o vale a acordar | Trocar terreno, blocos e minimapa num só lugar, com o ecrã escuro, e dizê-lo a quem já vive. `TerrenoMundo` passa a aceitar uma origem |
| **Quem falta entra a 12,5 m dele.** Numa sala isso cai na parede, e o grupo fica à espera para sempre, ou noutra sala *(provado: `Bando._entrar_em_onda`)* | Critério 3 | Entrar sempre pelas bocas, com `Bando.emboscar`, que já recebe uma lista de portas |
| Sete minutos é estimativa | Critério 1 | Mexer no número de grupos, nunca na vida deles |
| Parede e gente a tapar o herói numa tela pequena | Fotos de cada sala com 24 e 40 | Baixar a parede sul; tirar peças do meio |
| Firmar deixa a caça à sorte sem graça | O usuário deixa de ligar a Lendárias novas | Baixar os pontos por vitória, não o teto |
