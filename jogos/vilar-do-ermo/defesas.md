# Vilar do Ermo: como cada cidade se defende

> **A guerra saiu (2026-12-27):** a vila inimiga é fortaleza que se vence uma vez, para sempre, e vira lugar seguro. Onde aqui se lê retomada, tributo, arrancar os nomes, coluna, guarda, trégua ou leva, não há mais nada no jogo. Manda `revisao/d4/mapa.md`.

Responde ao usuário: zerou "tranquilamente" e quer descobrir "quantos e como os inimigos iriam se defender".
Completa as seções 6 e 8 do `gdd.md`; onde houver diferença, vale este arquivo. **n** = conquistas feitas, **F** = força.
Números novos: bloco da seção 8, para virar `projeto/dados/defesas.json`.

**Construído: os passos 1 a 9 da seção 7.** Onde o jogo difere do desenho está na seção 11, e vale o que está lá.

**A ideia em uma frase:** cada cidade tem um plano; o jogador descobre parte dele antes, é surpreendido pelo resto e vence
quando acha a resposta, não quando tem mais números.

## 1. As três defesas
| | Casal do Souto | Vilar do Ermo | Pedralva da Feira |
|---|---|---|---|
| **Plano** | Uma mulher corre para avisar | Linha fechada na boca da ponte | Rua vazia, gente escondida nas casas |
| **Pede do jogador** | **Alvo prioritário:** pegar quem corre | **Posição:** achar o tempo do golpe ou dar a volta | **Uso do exército:** mandar os mortos na frente |
| **Se errar** | Mais um grupo na mesma luta | Cinco lâminas juntas, e outra vez | Cercado, com a rua fechada atrás |
| **Se acertar** | Luta em pedaços pequenos | Cinco presos ao mesmo tempo, dano em dobro | Eles saem de costas para ele |
| **Fica de surpresa** | A corrida | A segunda linha | A rua que fecha |

Tudo usa figuras que já existem: Estêvão, Constança e Domingos, com cor e escala. **Conferido em `personagens/`:** nenhum outro
da vila tem animação; Martim e Maria têm modelo leve, mas zero ações.

### 1.1 Casal do Souto: "o ferro da eira"
Na eira pende um ferro de arado. Quem bate nele chama a vizinhança.

1. **Gatilho:** o primeiro grupo acorda. Depois do aviso (0,9 s), uma Vizinha dele larga a luta e corre até a eira. Se o grupo não
   tem Vizinha, uma entra por uma porta e corre.
2. **Leitura:** seta âmbar em cima dela, grito e a frase "Ela vai chamar os outros".
3. **Conta:** ela anda a 2,6 m/s e ele a 3,4. Do nascente até a eira são 26 m, 10 s. Ele começa uns 9 m atrás e ganha 0,8 m por
   segundo: sozinho alcança em 11 s, tarde demais se ela sair do nascente. O exército em Avançar (4,2 m/s) alcança em 5. Qualquer golpe a derruba.
4. **Se chega:** bate no ferro por 2,47 s (`alert`, interrompe com dano). No fim, acorda **1** grupo, o mais perto, que vem direto ao
   Venâncio. Com n = 1 ou mais, acorda 2.
5. **Posição que ajuda:** a entrada do sul fica a 19 m da eira. Quem está a menos de 6 m do ferro a faz desistir e voltar à luta.

**Bordas:** duas corridas por tentativa: caiu a primeira, outra sai do próximo grupo que acordar; morrer refaz. Se o primeiro grupo acordado já é o da eira, quem corre é do segundo. Sem caminho ou mais de 20 s
correndo, ela volta à luta. Ela conta como inimiga: o casal não cai com ela viva. Não ocupa vez de ataque.

### 1.2 Vilar do Ermo: "a linha da ponte"
Entre a ponte e o largo a passagem tem 5 m. A vila fecha essa boca com gente.

**Linha 1** (norte da lenha, avanço 108): 5 em arco de 2,6 m de raio, um a cada 1,6 m: Ajudante, Cepo, Ajudante, Cepo, Ajudante.
Um Capataz 2 m atrás. Substitui o grupo 3 do primeiro quarteirão. **Linha 2** (avanço 125, onde começa a rua): o grupo 1, com o seu Capataz.

1. **Guarda:** cada um fica na sua vaga, virado para a ponte. Não persegue, não recua, não hesita. Vaga vazia fica vazia.
2. **Golpe junto:** a cada 3,6 s, se alguém dele está a até 1,9 m do arco. O Capataz grita, o chão acende em faixa por 0,5 s, e todos
   golpeiam. O acerto vem 0,67 s depois (0,57 s da animação, em ritmo 0,85). **Total para reagir: 1,17 s.**
   **Guarda fechada:** na vaga um cobre o outro, e o golpe vale metade. Some quando a linha abre ou a lâmina prende.
3. **Janela:** as cinco lâminas prendem juntas, por 0,74 s, e o dano dobra. Um golpe do Venâncio pega até 5.
   Conta com F 2 e nível 3 (18 de dano, 36 dobrado): Ajudante de 40 cai em 2 janelas, Cepo de 80 em 3. São uns 11 s, sem contar os lacaios.
4. **Contra o Venâncio**, só um golpe da faixa vale (os outros caem na invulnerabilidade de 0,5 s). Cada lacaio leva no máximo um.
5. **Quatro jeitos de abrir:**

| Jeito | Efeito |
|---|---|
| Esperar o golpe e bater na janela | O caminho simples; não gasta nada |
| **Estalar** que pega 3 ou mais da linha | Abre por 4 s (3 e 2,5 com 1 e 2 conquistas): ninguém guarda vaga nem golpeia junto |
| Derrubar o **Capataz** | Sem grito não há golpe junto; em 4 s a linha vira grupo comum |
| **Dar a volta** e aparecer 3 m atrás dela por 0,5 s | Espanto de 1,2 s em todos e a linha se desfaz |

   A volta existe: passadiço, estrada da Feira, porta do poente. São 176 m em vez de 120, 14 s a mais, e ele passa antes pelo terceiro
   quarteirão. É troca de verdade: mais luta antes, linhas de graça depois (vindo por ali, ele pega de costas primeiro a Linha 2).
6. **Surpresa, a segunda linha:** quando restam 2 dos 5, eles viram as costas, correm até a Linha 2 e entram nela (até 7 no total). Quem os persegue
   os derruba de costas; quem para para erguer os corpos enfrenta a linha cheia. A Linha 2 segue as mesmas regras e não recua. No mesmo instante o
   sino toca: aqui ele chama a Linha 2, não um grupo solto.

**Bordas:** a lenha do norte continua entre a ponte e a linha; a linha espera 2,2 m atrás dela e não bate através. Enquanto há lenha, há 0 golpe junto.
Quem é empurrado volta à vaga em 1 s. Fugitivo sem caminho em 6 s luta onde está. Morrer refaz as duas linhas. O segundo e o terceiro
quarteirões e o chefe (Estêvão e Constança) seguem como hoje.

### 1.3 Pedralva da Feira: "a feira vazia"
Ele chega e não vê ninguém nas ruas de entrada. As casas estão cheias.

**Trecho de emboscada:** 10 m de rua de até 4 m, com 4 portas ou mais, no caminho entre uma entrada e um grupo, a 10 m ou mais da praça. O grupo
mais longe da praça de cada quarteirão espera lá dentro, fora de cena (nem desenha, nem conta nos 8).

1. **Sinais (os três sempre juntos):** janelas apagadas dos dois lados, enquanto o resto da vila tem luz; um fio de luz no pé das
   portas; um carro de mão encostado em cada ponta do trecho.
2. **Gatilho:** o Venâncio ou um lacaio passa do meio do trecho.
3. **Aviso de 0,8 s:** trincos batem, as portas acendem. Depois saem todos, dos dois lados, um a cada 0,15 s.
4. **Surpresa:** o carro cai e fecha a ponta por onde ele entrou. Vida 60; 3 lacaios o quebram em uns 5 s. A frente fica aberta.
5. **A resposta:** se o Venâncio está fora do trecho (3 m ou mais da borda) quando o lacaio dispara, o carro não cai, e quem sai
   ataca os lacaios de costas para ele: por 1,5 s não reage e leva dano em dobro. **Avançar** sem alvo manda o exército 6 m à frente: é para isso.
6. **Outra resposta:** contornar pela rua ao lado. O grupo continua lá e precisa cair para o quarteirão ser dele.

**Conta:** com F 4 são 4 da casa mais 3, todos juntos, em vez de 4 e depois 3. É mais gente ao mesmo tempo, não mais gente.

**Bordas:** a emboscada precisa de 4 vagas entre os 8; se não há, espera. Nunca duas juntas. Outro grupo na luta não a dispara. O carro só cai se ninguém está a menos de 1 m;
em 3 s sem espaço, não cai. Se o caminho até o marco sumir, não cai. O sino comum não acorda emboscada. Morrer refaz tudo,
no mesmo trecho: aprender o lugar é justo. O Almotacé segue como hoje: ele e Domingos na praça, com a ordem de 10 m.

### 1.4 Tipos futuros, em uma linha
- **Aldeia:** rua em ladeira, com carros de lenha que soltam rua abaixo: atravessar de porta em porta, entre um carro e outro.
- **Vila murada:** enquanto os lacaios batem na porta, a vila sai pela outra e ataca por trás: dividir o exército e escolher qual porta aguentar.
- **Cidade:** o sino da sé muda a guarda de um bairro para outro: atacar um para esvaziar o vizinho, e tomar a torre para calar o sino.

## 2. Quantos e como: o que se descobre antes
**Descobrir é parte do jogo, e quem conta são os mortos.** Combina com ele: é um copista, e anota o que ouviu.

| Quando | O que ele sabe | Como aparece |
|---|---|---|
| **Desde o início** | Nome, tipo, quarteirões e o aviso de força (já existe) | Mapa. O resto mostra "?" |
| **Notícia dos mortos** | 1 fato por grupo do campo, nesta ordem: **quantos** ("entre 20 e 35"), **como** (uma pista), **quem comanda** | O último a cair num grupo do campo traz a notícia. Erguer ou colher, tanto faz |
| **No caminho, a 40 m** | O que se vê | Casal: o ferro na eira. Vilar: cinco lanternas em fila na boca da ponte e pegadas para o passadiço. Pedralva: janelas apagadas |
| **Só lá dentro** | A surpresa de cada uma | Nenhum mapa conta |
| **Depois de cair numa surpresa** | O livro anota | A frase entra no mapa: morrer ensina |
| **Depois de tomar** | O número exato | Cartão: "Eram 26. 8 estavam nas casas. 2 min 40 s. O ferro não tocou" |

- **Pistas ("como"):** Casal, "No Souto, uma corre e todos vêm". Vilar, "Pela ponte ninguém passa de frente". Pedralva, "Se a feira está vazia, não entre".
- **"Quantos"** é a conta de verdade (posto, casas, chefe e ondas), com faixa de 25% e arredondada a 5. Nunca mente; muda se n mudar.
- **De quem é a notícia:** o primeiro inimigo do jogo dá "quantos" do Casal, para ensinar isso no primeiro minuto. Rondas e carroças falam do lugar mais
  perto: encontros 1 e 4 do Casal, 2 e 6 de Vilar, 3 e 5 de Pedralva. Se o lugar já é dele, falam do livre mais perto que ainda tem "?".
- **Nenhum botão novo.** Surge uma linha por 4 s, "O morto contou: ...", e o mapa guarda.
- Quem não quer saber não perde nada: notícia é só texto.

## 3. A notícia do vilão corre
Cada cidade tomada muda as que faltam. O jogador vê a mudança nos sinais e na frase do mapa, "Já sabem de você".

| n | Casal do Souto | Vilar do Ermo | Pedralva da Feira |
|---|---|---|---|
| **0** | A corrida; o ferro acorda 1 grupo | Uma linha de 5 e a segunda | 2 emboscadas |
| **1** | Ferro acorda 2; Capataz na eira; carro fecha a entrada do nascente (80 de vida) | Miliciano troca com um Cepo; 4 rondam a porta do poente | 3 emboscadas |
| **2** | Tudo isso, mais uma Rezadeira na eira | As duas linhas têm 1 Miliciano; a lenha do poente vai a 200 | 4 emboscadas, e um trecho falso: apagado e vazio |

- **Refugiados:** quem foge de uma cidade vai para a próxima. É o que `defensores_por_conquista` passa a significar: 0,16, ou seja, +2 no Casal, +5 em Vilar e +8 em Pedralva por
  conquista. Saem das casas, nunca além de 8 por grupo. A frase diz "Chegou gente do Souto".
- **Aprendem o seu jeito.** O jogo conta o dano feito na última conquista, por três fontes. A maior vira hábito, e a próxima cidade responde:

| Fonte | Limite | A próxima responde | A frase |
|---|---|---|---|
| Estalar | 30% ou mais | Cercam 0,8 m mais longe e a 1,5 m um do outro: o estouro pega menos | "Já sabem dos ossos que estalam" |
| Lacaios | 45% ou mais | 1 Miliciano (caça lacaio) no lugar de 1 comum por quarteirão | "Vêm aos ossos primeiro" |
| O golpe dele | 45% ou mais | 1 Corredeira (vai nele por trás) no lugar de 1 comum por quarteirão | "Vêm atrás do frade" |

  Uma resposta por cidade. Nenhuma passou do limite: nenhuma resposta. Vale a maior parte acima do seu limite. É incômodo, nunca proibição: o estilo dele continua funcionando.

## 4. A retomada: a primeira versão
**Substituída pela guerra viva (`resistencia.md`), construída em 2026-12-25.** Já não é uma vez por vale: são tramas repetidas,
desde a primeira conquista, e a cidade **cai de verdade** (menos a última dele). Daqui continuam a valer os avisos, a ponta na tela,
o desvio para cruzar com ele e a falta que faz quem cai na estrada.

Construída como **uma coluna na estrada**, uma vez por vale. É a "saída em grupo" da última cidade.

1. **Gatilho:** 5 s de calma depois da segunda conquista, se resta um lugar livre, com ou sem tributo. Espera chefe, dobre ou luta acabar.
2. **Efeito:** 8 pessoas (1 Capataz) saem da cidade livre e andam pela estrada até a última que ele tomou, em 90 s ou pouco mais.
   Se ele está perto e fora da cidade, saem da estrada para cruzar com ele. Recado grande com corno, que segura os outros textos e some em luta; outro a 45 m; ponta na tela, "Mapa !" e estandarte.
   Longe, é só um ponto na estrada; perto, é um grupo com `rota`, que já existe. F da cidade de origem menos 1.
3. **A escolha:**

| | Cortar a coluna na estrada | Ignorar e atacar a cidade |
|---|---|---|
| Ganha | **Cada um que cai é um a menos na última cidade**, 1 item, experiência em 1,5 vez | Tempo |
| Custa | Luta fora do chão frio, exército gasto | O tributo de lá para até ele vencer os que chegaram |

4. **Se chegam:** ficam na praça de lá, e o tributo para. Conquista, conta, marco, viagem e exército **nunca** se perdem. Vencê-los faz o tributo voltar.
5. **Bordas:** tomou a última cidade com a coluna viva: ela foge e o tributo volta. Sobraram alguns: seguem viagem. Morrer: a coluna continua de onde
   estava, com quem sobrou. Todos os nomes arrancados: ela sai igual, só não há tributo para parar. Um que cai tira um de casa da cidade de origem, no quarteirão com mais gente.
   Salvar: origem, destino, tempo andado, vivos.

**Fica de fora:** repetição a cada 240 a 330 s, guarnição, perder o lugar (`estado.perder` não é chamado).

## 5. O dobre só ouve quem ele ergueu (resolve o critério 6)
**Problema:** quem só colhe toma o Casal e Vilar com os lacaios grátis do ossário.

- **Emprestado:** todo lacaio que nasce do ossário, na partida ou depois da morte. Luta igual, quebra lenha igual, mas **não conta no dobre**.
  Aparência: o risco do crânio a 35% do brilho. Lacaio erguido de corpo, do Cortejo ou do tributo conta.
- **Contas cheias não travam:** erguer com as contas cheias troca o emprestado de menos vida, que afunda. Sem emprestado, recusa, como hoje.
- **Sem beco sem saída:** a primeira onda vem com 0% da barra, não 10%, e traz corpos. Se não há inimigo, corpo nem lacaio dele no círculo,
  uma Vizinha entra a cada 20 s, sem dar experiência nem item.
- **Na tela:** a barra conta só os dele, "0 de 2". Na primeira vez: "O sino só ouve quem você ergueu".

**Medido num protótipo fora do projeto:** só colhendo, com ossário, 12 de 12 jornadas ficaram sem nenhum lugar em 40 min. Antes, tomavam dois.
Misturando, o Casal continua em 100%, para o mediano e para o iniciante.

## 6. Dificuldade
### O que a medida mostrou
Rodei o piloto numa cópia do jogo de hoje, antes das defesas novas. Só a parte dos números foi medida; **as três defesas ainda não**.

Pior etapa de cada cidade, por tentativa. C = Casal, V = Vilar, P = Pedralva; 12 jornadas por linha (8 na primeira).
"Protótipo" = emprestado fora do dobre e primeira onda em 0% (seção 5).

| Quem, ordem | Números | 1ª cidade | 2ª | 3ª | Mortes | Minutos |
|---|---|---|---|---|---|---|
| Mediano, CVP | Os de hoje | 100% | 100% | 100% | 0 | 14,4 |
| Iniciante, CVP | Os de hoje | 100% | 100% | 80% (chefe) | 0,4 | 16,9 |
| Mediano, CPV | Dano 0,28 e 4 de casa em Pedralva | 100% | **67%** (4º quarteirão) | 92% | 0,6 | 15,1 |
| Mediano, CVP | Protótipo, dano 0,40, defensores 0,16, 4 de casa, ronda dupla na F 4 | 100% | 100% | 100% | 0 | 15,7 |
| Mediano, CVP | **Protótipo com a proposta abaixo** | 100% | 100% | 100% | 0 | 16,0 |
| Mediano, CPV | Idem | 100% | 80% (4º quarteirão) | 100% | 0,2 | 15,3 |
| Mediano, VCP | Idem | 92% | 100% | 92% | 0,2 | 16,4 |
| Iniciante, CVP | Idem | 100% | 92% | 100% | 0,1 | 17,9 |
| Iniciante, CVP (8) | Protótipo, dois grupos juntos em todo lugar | 100% | **40%** (3º quarteirão de Vilar) | 88% | 1,6 | 18,0 |

Com 12 jornadas, uma morte muda uns 8 pontos: diferença menor que isso é sorte. Na última linha, 1 das 8 jornadas travou; vale investigar.

Conclusões:
- **Número sozinho não aperta quem já sabe jogar.** Na ordem sugerida, o mediano não morre em 12 jornadas nem com `dano_por_forca` em 0,40.
- **O salto para 53% tem lugar certo:** repeti o teste, e só desaba quem vai a Pedralva em segundo, no 4º quarteirão. Por isso Pedralva
  **fica com 3 de casa**, e o 4º quarteirão só ganha emboscada com n = 2.
- **O iniciante sente primeiro.** Subir dano castiga quem erra; situação nova alcança também quem acerta. O aperto vem das defesas, e o dano sobe pouco.
- **Dois grupos juntos:** no Casal o iniciante aguenta (100%), então a corrida perdida não o barra. Em Vilar, não (40%): linha e grupo solto nunca
  acordam juntos, e só a Linha 2 pode ser reforçada.

### Mudanças de partida
| Campo | De | Para | Por quê |
|---|---|---|---|
| `mundo:dificuldade.dano_por_forca` | 0,24 | **0,28** | Erro custa mais a partir da segunda cidade; o Casal (F 0) não muda |
| `mundo:dificuldade.defensores_por_conquista` | 0,04 | **0,16** | Refugiados. Se passar de 1 por grupo, dar outra volta pelos grupos |
| `mundo:conquista.dobre.ondas_em` | 0,1 no começo de cada lista | **0,0** | Seção 5 |
| `mundo:conquista.reforco_de_porta.gente_de_casa.vila_de_mercado` | 3 | 3 | Não mexer (acima) |
| `mundo:dificuldade.vida_por_forca` | 0,17 | 0,17 | Vida só alonga |
| `regras:venancio`, `lacaio`, `corpo` | | | Não mexer agora |

### Metas
Por tentativa de cada etapa (quarteirão, chefe, dobre), com 16 jornadas ou mais por ordem e o piloto já usando as respostas da seção 1.

| Medida | Hoje | Meta |
|---|---|---|
| Mediano, pior etapa do Casal quando é o primeiro | 100% | 95% ou mais |
| Mediano, pior etapa da **segunda** cidade | 100% | **85 a 97%** |
| Mediano, pior etapa da **terceira** cidade | 100% | **70 a 90%** |
| Mediano, calor mínimo médio: Casal, segunda, terceira (pior quarteirão) | 83, 66, 43% | 65 a 85, 45 a 60, 25 a 40% |
| Mediano, mortes no vale | 0 | 1 a 3 |
| Iniciante, pior etapa: Casal, segunda, terceira | 100, 100, 80% | 95, 75 e 50% ou mais |
| Minutos no vale, mediano | 14 | 17 a 21 |
| Travou; ou alguma etapa abaixo de 50% em qualquer ordem | 0 | 0 |

**Se fugir da meta**, uma mudança por vez e medir de novo:
1. Fácil: `dano_por_forca` de 0,04 em 0,04, até 0,40; depois `golpe_junto_a_cada_s` 3,6 para 3,0.
2. Difícil só com Pedralva em segundo: 2 emboscadas com n = 1, não 3. Não baixar o dano geral.
3. Difícil para o iniciante em Vilar: faixa acesa de 0,5 para 0,7 s.
4. Difícil para o iniciante no Casal: a que corre passa de 2,3 para 2,0 m/s.

**O piloto precisa aprender**, senão a medida não vale: correr atrás da mensageira; sair da faixa e bater na janela; Estalar na linha; mandar Avançar em
trecho apagado metade das vezes (mediano) ou nunca (iniciante). E um interruptor por defesa (`ligada`), para medir cada uma sozinha.

## 7. Ordem de construção
Cada passo é jogável, medido e pode ser publicado sozinho.

| # | Passo | Pronto quando |
|---|---|---|
| 1 | Emprestado no dobre, primeira onda em 0%, cartão "Eram 26" | Só colher: 0 lugares |
| 2 | **Linha da ponte**, com a segunda linha | Os quatro jeitos de abrir funcionam |
| 3 | **Emboscada**, com sinais e carro | Mandar os mortos na frente rende o dano em dobro |
| 4 | **A corrida** no Casal | Dá para pegar e dá para perder |
| 5 | Números da seção 6 e medida nas três ordens | Metas |
| 6 | Notícia dos mortos no mapa | Todo "?" pode ser respondido |
| 7 | Preparo por n e refugiados com a frase | Três ordens, três Pedralvas diferentes |
| 8 | A coluna | Quem cai na estrada falta na cidade |
| 9 | Aprendem o seu jeito | A frase bate com a resposta |

**Se apertar, corte de baixo para cima:** 9, 8, o trecho falso, as rondas do poente, a notícia "quem comanda". **Não corte:** 1, 2, 3, 4 e o cartão.

**Peso:** nenhuma figura a mais; o teto de 8, 7 e 3 vale também para linha, emboscada e coluna. Peças de cenário novas, feitas aqui: ferro da eira, carro de mão, fio de luz na porta.
Lanternas e janelas apagadas usam o que já existe. A emboscada é o pior momento para engasgo: nada de criar 7 pessoas no mesmo quadro.

**No código:** `Bando`, `reforco_de_porta`, `fechar` e `abrir` do terreno, `rota`, `espantar` e o aviso no chão já fazem boa parte. Falta em `Campones`: guardar vaga,
correr até um ponto e golpear por ordem. No gerador: marcar vagas das linhas, trechos e carros (o fechamento tem de existir no terreno antes de `pronto()`).
O save conta lacaios só pelo número: precisa guardar quantos são emprestados.

## 8. Números (`projeto/dados/defesas.json`)
```json
{
  "_leia": "Defesa propria de cada tipo de lugar. Metros, segundos, m/s. Listas por_n = valor com 0, 1 e 2 ou mais conquistas. Desenho em defesas.md.",
  "casal": {
    "ligada": true,
    "mensageira": {"tipo": "vizinha", "corridas_por_n": [2, 2, 2], "velocidade": 2.6, "sai_apos_s": 0.7, "desiste_s": 20.0, "guarda_do_ferro_m": 6.0, "bate_animacao": "alert"},
    "ferro": {"acorda_grupos_por_n": [1, 2, 2]},
    "eira_por_n": [[], ["capataz"], ["capataz", "rezadeira"]],
    "carro_no_nascente": {"desde_n": 1, "vida": 80}
  },
  "vila_de_ponte": {
    "ligada": true,
    "linha_1": {"centro": [270.0, 105.9], "raio": 2.6, "meio_angulo_graus": 70, "vagas": ["ajudante", "cepo", "ajudante", "cepo", "ajudante"], "capataz_atras_m": 2.0, "substitui_grupo": 3},
    "linha_2": {"centro": [270.0, 122.4], "raio": 2.6, "usa_grupo": 1, "maximo": 7, "recua": false},
    "golpe_junto_a_cada_s": 3.6,
    "faixa_acesa_s": 0.5,
    "ritmo_ataque": 0.85,
    "alcance_da_faixa_m": 1.9,
    "volta_a_vaga_s": 1.0,
    "coberto_vezes": 0.5, "estalar_abre": {"pega": 3, "por_s_por_n": [4.0, 3.0, 2.5]},
    "sem_capataz_desfaz_s": 4.0,
    "pelas_costas": {"atras_m": 3.0, "por_s": 0.5, "espanto_s": 1.2},
    "recua_com": 2,
    "recuo_desiste_s": 6.0,
    "milicianos_por_n": [0, 1, 2],
    "ronda_do_poente_por_n": [0, 4, 4],
    "lenha_do_poente_por_n": [120, 120, 200]
  },
  "vila_de_mercado": {
    "ligada": true,
    "emboscadas_por_n": [2, 3, 4],
    "quarto_quarteirao_desde_n": 2,
    "trechos_falsos_por_n": [0, 0, 1],
    "trecho": {"comprido_m": 10.0, "rua_ate_m": 4.0, "portas": 4, "porta_ate_m": 7.0, "longe_da_praca_m": 10.0},
    "vagas_minimas": 4,
    "aviso_s": 0.8,
    "sai_um_a_cada_s": 0.15,
    "carro": {"vida": 60, "livre_m": 1.0, "desiste_s": 3.0},
    "de_costas": {"venancio_fora_m": 3.0, "por_s": 1.5, "dano_vezes": 2.0}
  },
  "noticia": {
    "fatos": ["quantos", "como", "quem"], "faixa_pct": 25, "arredonda_a": 5, "linha_s": 4.0, "sinais_a_m": 40.0,
    "encontro_fala_de": {"primeiro": "casal_do_souto", "encontro_1": "casal_do_souto", "encontro_2": "vilar_do_ermo", "encontro_3": "pedralva", "encontro_4": "casal_do_souto", "encontro_5": "pedralva", "encontro_6": "vilar_do_ermo"}
  },
  "habito": {
    "estalar": {"parte_minima": 0.30, "cerco_mais_m": 0.8, "entre_eles_m": 1.5},
    "lacaios": {"parte_minima": 0.45, "troca_por": "miliciano", "por_quarteirao": 1},
    "golpe": {"parte_minima": 0.45, "troca_por": "corredeira", "por_quarteirao": 1}
  },
  "coluna": {"ligada": true, "com_conquistas": 2, "espera_s": 5, "avisa_perto_m": 45, "entre_avisos_s": 11, "chega_em_s": 90, "pessoas": 8, "capatazes": 1, "forca_menos": 1, "xp_vezes": 1.5, "itens": 1, "vezes_por_vale": 1},
  "dobre": {"emprestado_conta": false, "risco_do_emprestado": 0.35, "socorro": {"tipo": "vizinha", "a_cada_s": 20.0, "xp": 0, "item": false}}
}
```
`centro` das linhas é (x, avanço). Uma casa ou marco no arco: a vaga anda até o ponto livre mais perto, a até 1 m.

## 9. Encomendas ao Estúdio de Personagens
Nada trava: tudo acima funciona com o elenco de hoje.

| Quem | O que falta | O que melhora | Até lá |
|---|---|---|---|
| **Martim, o Vara** | As 7 ações (modelo leve pronto) | Segunda fila da linha da ponte, batendo por cima da primeira | Linha de uma fila |
| **Maria, a Fornada** | As 7 ações (modelo leve pronto) | Ocupa a rua da emboscada sozinha | O carro fecha a rua |
| **Constança** | `work_strike-loop`: bater num ferro pendurado, de pé | O gesto da eira | `alert`, com o som do ferro |
| **Estêvão** | `guard-loop`: ferramenta à frente, pés plantados | A linha parada se lê de longe | `idle-loop`, com lanterna ao pé |
| **Sancha, a Garça** | Terminar modelo, 7 ações, flecha solta | Defesa dos tipos murada e cidade | Fatia 3 |

## 10. Critérios (sim ou não)
1. No Casal, a mensageira sai correndo no primeiro alarme; derrubada antes do ferro, nenhum grupo extra acorda; se chega, acorda 1.
2. Em Vilar, os cinco da linha golpeiam juntos, com a faixa acesa 1,17 s antes do acerto, e as cinco lâminas prendem ao mesmo tempo.
3. Cada um dos quatro jeitos de abrir a linha funciona, e entrar pelo poente permite chegar pelas costas dela.
4. Com 2 da linha de pé, eles correm e entram na segunda linha.
5. Em Pedralva, todo trecho de emboscada tem os três sinais, e nenhuma emboscada sai de trecho sem sinal.
6. Lacaio que dispara a emboscada com o Venâncio fora do trecho: o carro não cai, e quem sai leva dano em dobro por 1,5 s.
7. Fechado o carro, sempre há saída: pela frente ou quebrando-o.
8. O mapa mostra "?" no que ele não sabe, e o número exato só aparece depois da conquista, igual ao de quem caiu e fugiu.
9. Pedralva com 0, 1 e 2 conquistas tem 2, 3 e 4 emboscadas.
10. Cada um da coluna que cai na estrada falta na cidade de origem; as contas do exército nunca se perdem, a cidade e o marco sim, até reconquistar.
11. O piloto que só colhe, usando o ossário, não toma nenhum lugar; o que mistura cumpre as metas da seção 6 nas três ordens.
12. Nunca passa de 8 inimigos, 7 lacaios e 3 corpos, 150 desenhos e 250 mil triângulos, com linha, emboscada ou coluna em cena.

## 11. O que foi construído diferente
Quem entra em cada cidade além dos sorteados (Vara, Garça, Fornada) está em `combate.md`, seção 6.

| Onde | Desenho | Construído | Por quê |
|---|---|---|---|
| 1.1 carro no nascente | Fecha a entrada | Só atrapalha: 3,6 m, 80 de vida | O casal é aberto por todos os lados |
| 1.1 leitura | Seta em cima dela | Também uma ponta âmbar em volta do frade quando ela sai da tela | Em 1 s ela já não aparecia no celular |
| 1.2 linha | | Ninguém passa entre dois guardas de pé; a faixa pintada é exatamente a que acerta | Passar por dentro anulava os quatro jeitos |
| 1.2 linha 2 | 5 e o Capataz | Os de casa entram nas vagas que abrem; a Linha 1 não tem de casa | Conta de defensores igual à do mapa |
| 1.2 recuo | Correm | A 2,8 m/s | Menos que os 3,4 dele: dá para pegar de costas |
| 1.2 seta | | Quem ainda não começou é levado à ponte; a volta pelo poente é descoberta | A seta mandava para trás da linha |
| 1.3 gatilho | Passa do meio | A 1,3 m do meio | Lacaio que para ao lado do meio também dispara |
| 1.3 carro | | Volta a abrir quando o grupo da emboscada cai | Senão a rua ficava fechada à toa |
| 2 no caminho | A 40 m | A 20 m da borda, em uma linha de texto e nos sinais | A câmera enxerga 18 m |
| 3 refugiados | Em todo grupo | Pedralva com n = 1: nenhum no 4º quarteirão (`refugiado_no_quarto_desde_n`) | Medido: iniciante caía 4 em 5 vezes ali |
| 5 save antigo | | Os lacaios do save contam como dele | Não havia como saber |
| 6 dano | 0,28 | **0,36** | Passo 1 da ordem de ajuste; com 0,40 a segunda cidade caía a 67% |
| 6 golpe junto | 3,6 para 3,0 se fácil | Fica 3,6 | Medido: 3,0 não mudou nada |

| 3 hábito | "A maior parte acima do seu limite" | Vale a fonte que mais **passa do próprio limite**, e não a de maior dano | 38% de estouro diz mais do jeito dele que 47% de golpe |
| 3 hábito | | Cada conquista reescreve o hábito; a troca só entra em cidade ainda livre, sem mudar o total de gente | Uma resposta por cidade, sem somar |
| 4 tempo | 90 s | 90 s em duas rotas; 129 s de Vilar ao Casal | São 283 m: em 90 s correriam a 3,1 m/s, quase o passo dele |
| 4 destino | Uma cidade dele | A última que ele tomou, com ou sem tributo; e ela desvia para cruzar com ele | Medido: marchando para a mais perto, 25 de 48 jornadas acabavam sem vê-la |
| 4 gatilho | 60 s | 5 s de calma | Com 60 s ele já estava lutando na última cidade |
| 1.1 corrida | Uma | Duas | O ferro quase nunca tocava |
| Todas | | `aperto`: os das casas entram mais cedo e vêm mais; na estrada chega gente atrás da ronda | Só Pedralva apertava |
| Todas | | `folga`: cada queda num quarteirão manda gente para casa, e a força baixa da 2ª em diante; no chefe, desde a 1ª. O save guarda | O iniciante não fica preso |
| Chefes | Caseira e Estêvão acertam um | Varrem o que o aviso mostra | Eram o trecho mais fácil; medidas em `combate.md`, 5 |
| 4 gatilho | | Só sai enquanto a cidade de origem ainda tem quarteirão de pé | Depois disso não sobra casa de onde tirar gente |
| 4 praça | | Param do lado oposto ao marco, a mais de 9 m | Quem viaja para lá não nasce no meio deles |
| 4 baixas | Um a menos por queda | Só quem cai **na estrada**; nunca o último de um grupo. Na praça não há item nem experiência a mais | Grupo vazio nunca cairia, e o quarteirão ficaria preso |
| 4 seta | Seta | Ponta vermelha com os metros, sempre; a seta do chão só vai a ela se for marcada no mapa | A seta do chão já serve ao destino dele |
| 1.3 celular em pé | | A câmera recua e divide o quadro com a porta | Quem saía de costas ficava na beirada |

**Medidas finais** estão em `tecnica.md`, em "Piloto e medida".
