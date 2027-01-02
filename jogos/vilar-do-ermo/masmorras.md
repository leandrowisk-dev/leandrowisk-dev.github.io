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
| 3 | **Celeiro do Casal** | Abrir caminho entre fardos a arder | A Caseira: Lendária de um **encaixe** à escolha |
| 4 | **Cisterna de Pedralva** | Abrir três comportas; a água baixa e mostra o caminho | Almotacé e Cravo (`almotace`): um **poder que falta**, à escolha entre 3 |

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
- **Fora do alvo:** a **Galeria no Tormento 3** (63%; o alvo é até 40%), com o lugar 4 a fazer 16 de 28 quedas. Por tentar: uma elite a menos no lugar 4, só no Tormento 3.
- Chave acima de 30 s: 15% no Tormento 2 e 18% no 3. Não se mexeu.
