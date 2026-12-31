# Vilar do Ermo: GDD do mundo aberto

> **A guerra saiu (2026-12-27):** a vila inimiga é fortaleza que se vence uma vez, para sempre, e vira lugar seguro. Onde aqui se lê retomada, tributo, arrancar os nomes, coluna, guarda, trégua ou leva, não há mais nada no jogo. Manda `revisao/d4/mapa.md`.

> **O que vale agora (2026-12-25):** calor, dízimo, colher, aquecer, erguer à mão, botões e níveis de peça daqui são os do jogo de antes da B1a; manda o `livro/` (vida, mana, poção, esquiva, exército sozinho) e a ordem de `builds.md`, 6.1.

Números: `projeto/dados/mundo.json` (lugares, força, corrupção), `rpg.json` (níveis, itens, inimigos) e
`regras.json` (luta básica). O JSON manda se houver diferença. **A luta da fatia 1 continua valendo**
(`gdd-fatia-1.md`, seções 4 e 5): ataque, corpo, tempos de erguer e colher, medo da vila, vez de atacar,
machado preso. O que muda nela está na seção 12.

**F** = força do lugar. **n** = cidades já tomadas alguma vez; perder uma não o baixa. Cidade retomada pela vila tem força própria.

**Como cada cidade se defende, o que se descobre antes, a retomada e as metas de dificuldade estão em `defesas.md`**, que manda
nesses assuntos (2026-12-24). Tudo de lá está construído. **A retomada passou para `resistencia.md`** (guerra viva) e o que muda o mapa, para `eventos.md`.

## 1. Em uma frase
O jogador é o Venâncio, anda livre pelo mundo e **junta um exército de mortos para tomar cidade por cidade**,
enquanto a gente que sobra fica mais forte, mais unida e tenta retomar o que perdeu.

## 2. Ciclo
- **A cada 10 s:** apontar o exército, escapar do machado, decidir o que fazer com o corpo.
- **A cada 3 a 5 min:** tomar um lugar pequeno, ou um ou dois quarteirões de um grande.
- **Entre conquistas:** subir de nível, vestir uma peça, escolher o próximo alvo no mapa, escolher o que fazer com
  o lugar tomado.

## 3. Decisões

| Decisão | De um lado | Do outro |
|---|---|---|
| Para onde ir | Lugar pequeno: seguro, dá pouco | Lugar grande: escola dura com 3 lacaios, dá o maior salto |
| O corpo | **Erguer:** 8 de calor, mais exército | **Colher:** 20 ou 12 de calor agora |
| O lacaio | Guardar: bate, serve de isca e apressa o dobre | **Deixar o corpo no chão para o Estalar:** o estouro fere todos em volta |
| A cidade tomada | **Tributo:** lacaios e itens com o tempo, mas a vila tenta retomar | **Arrancar os nomes:** força na hora e para sempre, mas o mundo endurece 1 |
| O ponto de nível | Venâncio, exército ou habilidade | |
| Onde lutar | Puxar o grupo para o chão frio, que cura lacaios e ergue de graça | Avançar rápido, com chão vivo que dá mais calor |

## 4. O exército é o coração
**Problema medido:** só colher vencia 98% e misturar 95%. Cinco regras resolvem isso:

1. **Tranqueira cai à pancada, de quem for.** O golpe do herói conta uma vez, o do lacaio duas. Nenhum lugar do vale pede ajudantes: servem às seis classes.
2. **O herói na praça faz o dobre andar sozinho**, a 60% do ritmo cheio (seção 6). Os lacaios que ele ergueu só o apressam; o emprestado do ossário luta, mas não conta (`defesas.md`, 5).
3. **Sem lacaio de pé, a vila perde o medo:** 4 (Combate) atacam o Venâncio por vez, ninguém hesita nem recua.
4. **Dízimo:** cada inimigo derrubado por lacaio devolve 2 (Combate) de calor. O exército sustenta; colher é socorro.
5. **Colher rende menos** (35 e 20 viram 20 e 12) e **erguer custa menos** (15 vira 8).

**Contas** (lacaios de pé): 3 no nível 1, +1 nos níveis 4, 6, 8 e 10, teto de 7. Quem já tinha mais num save antigo não perde nenhum. Cada conta além do teto dá +8% de vida
e dano a todos os lacaios. Com a versão leve do Venâncio, o teto sobe para 14.

- **Lacaio de elite:** corpo de capataz ou chefe vira um lacaio 8% maior, com 1,6 vez a vida e 1,4 vez o dano. No máximo 2.
- **Ossário:** em qualquer marco, a até 4 m e 3 s sem luta, nasce um lacaio de graça a cada 4 s, até ter 3; ele também se aquece, 12 de calor por segundo (Etapa B).
  Por isso ninguém fica preso sem exército. São **emprestados**: com as contas cheias, erguer um corpo troca o de menos vida.
- **Formação:** 3 por fila atrás dele; lacaio nunca bloqueia o Venâncio.

**Previsão, não medida.** Simulação simples em Python: sem espaço, beco, habilidades, chão frio nem o comportamento especial das
variantes; metade dos pontos em treinos. Com os números da fatia 1 ela dá 98, 100 e 35% em 67 s (misturar, só colher, só erguer); o piloto
mediu 95, 98 e 50% em 87 s. Serve para comparar, não para garantir. Chance de vencer o quarteirão mais fácil e o mais difícil, em trechos
seguidos, com calor cheio no início de cada um:

| Conquista | Misturar | Só erguer | Só colher |
|---|---|---|---|
| 1ª, Casal do Souto (F0) | 100% | 98% | 37%, e não faz o dobre |
| 2ª, Vilar do Ermo (F2) | 99 a 100% | 99 a 100% | 3 a 45%, idem |
| 3ª, Pedralva da Feira (F4) | 89 a 100% | 55 a 100% | 0 a 1%, idem |
| Pedralva primeiro (F2, só 3 lacaios) | 46 a 100% | 1 a 100% | 0 a 5%, idem |

Em lugar pequeno, só erguer e misturar empatam: colher só faz falta em Pedralva e no aperto. É o preço de pôr o exército no centro.

## 5. Mundo

### Regiões
| Região | Fatia | Tamanho | Lugares | Abre |
|---|---|---|---|---|
| **Vale do Ermo** | 2 | 380 × 240 m | casal, vila de ponte, vila de mercado | Início |
| Serra dos Castanheiros | 3 | 460 × 320 m | aldeia, vila de ponte, vila de mercado | 2 conquistas |
| Ribeira das Barcas | 3 | 520 × 360 m | aldeia, 2 vilas muradas | 5 conquistas |
| Terra do Bispo | 4 | 560 × 420 m | cidade, 2 casais | 8 conquistas |

### Andar e escolher
- **Livre dentro da região.** Rio só se cruza em ponte, vau ou passadiço. Nada obriga uma ordem.
- **Estrada:** 4,0 m/s na estrada e 3,6 fora, depois de 3 s sem luta. Em luta vale 3,4.
- **Mapa** (botão no canto, pausa o jogo): mostra desde o início os três lugares, o tipo, quantos quarteirões faltam e o aviso de força:
  *fácil, justo, perigoso, muito perigoso* (F + força do tipo, menos as contas ganhas desde o início). O resto abre a 30 m. Tocar num lugar põe a seta do chão nele.
- **Viagem rápida:** no mapa, para o mosteiro ou qualquer lugar conquistado. Exige 5 s sem luta; ele toca a campainha
  (`summon`), a tela escurece e o exército vai junto. Sem custo. Recusada com dobre em andamento.
- **Borda da região:** mato fechado e muro de pedra; não há parede invisível em campo aberto.

### Encontros no campo: a horda
Números em `dados/horda.json` e `dados/elites.json`; como está feito, em `tecnica.md`, "A horda".
- **24 postos** no campo, metade com outro bando do outro lado da estrada. Um bando tem 7 a 12 pessoas e uma receita do lugar: ceifa, matilha (lobos), feira, milícia, romaria, carroça com baú.
- **Cada um no seu papel:** escudos por fora, fracos no meio; quem atira, cura e manda fica atrás.
- **Cadeia:** um bando que acorda chama os que estão a até 13 m, no máximo dois por luta.
- **Ondas:** quem não cabe em cena entra de seis em seis, cada onda de um lado diferente.
- **Quantos cabem:** 24 de pé, ou 14 ou 40 conforme o aparelho aguenta. Muda só entre dois bandos.
- **Quem ataca:** 4 a 8 de cada vez, no máximo 2 com golpe avisado no chão. Os outros cercam em rodas.
- **Mato:** fora da estrada, 6,5 s a andar sem luta e o mato mexe; um segundo depois sai gente dali. Nunca na base, num lugar de atividade ou com pouca vida.
- **Força pela distância:** até 60 m de São Romão, uma a menos que as conquistas; de 60 a 130 m, igual a elas; mais longe, uma a mais. O campo nunca é mais duro que a cidade que se segue (F2 em Vilar, F4 em Pedralva).
- **Quem está sem arma foge e nunca é ferido.**

**Elites de bando.** Da primeira conquista em diante, um bando do campo em cada cinco tem uma; em Vilar, dois quarteirões; em Pedralva, os quatro (`elites.json`, `vilas`). É gente que já existe, maior, com aro laranja, vida à vista e o poder no nome ("Lenhador das Brasas"). Um poder até a força 2, dois daí em diante. Os do bando herdam-no fraco, um em cada três.

| Poder | O que faz | Como se responde |
|---|---|---|
| **das Brasas** | O chão debaixo dele avisa 0,9 s e arde 4 s, em toques pequenos que no Normal não o fazem tropeçar | Sair do círculo |
| **da Paliçada** | Uma paliçada curta fecha-lhe o caminho por 4 s | Dar a volta |
| **do Laço** | Metade do que ela leva passa para os três mais perto, por um fio à vista | Bater em todos juntos |
| **do Rastilho** | Ao cair, o chão avisa 1,3 s e rebenta | Afastar-se |

**O prêmio é do bando, não da cabeça:** mais gente, o mesmo prêmio. Parte da experiência e quase todo o ouro dos comuns saem quando cai o último, e a peça também, onde ele caiu. A elite, o Capataz e o chefe pagam na própria queda; a elite larga sempre uma peça Mágica ou melhor.

**Um golpe não rende vinte vezes** (`combate.json`, `por_golpe`): no máximo 15 de mana e 2% da vida por roubo, e só as 5 primeiras quedas disparam efeitos "ao abater".

## 6. Cidades

| Tipo | Metros | Casas | Casas/ha | Gente/ha | Defensores | Quarteirões | Tranqueiras (vida) | Força | O que muda no jogo (defesa própria: `defesas.md`) |
|---|---|---|---|---|---|---|---|---|---|
| **Casal** | 56 × 56 | 5 | 16 | 45 | 14 | 1 | nenhuma | 0 | Aberto por todos os lados: dá para cercar. Sem sino |
| **Aldeia** | 90 × 60 | 14 | 26 | 48 | 26 | 2 | 1 (150) | 1 | Rua única: os grupos vêm em fila |
| **Vila de ponte** | 120 × 70 | 32 | 38 | 40 | 34 | 3 | 3 (120) | 1 | Gargalo de 5 m na ponte, ou volta longa pelo poente |
| **Vila de mercado** | 100 × 90 | 78 | 87 | 58 | 52 | 4 | 3 (200) | 2 | Becos de 2,4 m: o exército vira fila e sai gente das portas; praça larga no meio |
| **Vila murada** | 130 × 110 | 140 | 98 | 56 | 80 | 6 | 2 (600) | 2 | Cerco: manter lacaios vivos na porta enquanto a vila sai por outra |
| **Cidade** | 200 × 160 | 340 | 106 | 41 | 130 | 9 | 6 (500) | 3 | Vários bairros murados, cada um com o seu capataz; toma-se em várias sessões |

**Sorteio com semente:** cada lugar sai de `tipos_de_lugar` (traçado, rua, beco, pegada e altura das casas, entradas, raio da
praça, grupos). Regras: a praça primeiro, depois ruas das entradas até ela, casas viradas para a rua, becos entre elas.
Toda porta de casa, praça e entrada tem caminho de 2,4 m ou mais; se não tiver, sorteia de novo com semente + 1.
Mesma semente, mesmo lugar.

**Casa na frente da câmera** baixa para 0,6 m (Etapa B) de altura em 0,2 s. Sem isso, beco esconde o jogador.

### Tomar uma cidade
| Etapa | Gatilho | Efeito | Bordas |
|---|---|---|---|
| **1. Entrar** | Chegar à tranqueira | Lacaios a até 8 m batem nela sozinhos, com o dobro do dano (Etapa B); cai em 0,6 s | 3 lacaios iniciais levam 8 a 13 s nas vilas da fatia. Sem lacaio: o golpe do herói também a derruba |
| **2. Quarteirões** | Vencer todos os grupos dali | Vira **marco** (volta da morte, ossário), as casas apagam, abre um baú, devolve 40% do calor (Etapa B) | Morrer no meio repovoa só o quarteirão incompleto |
| **3. Sino de rebate** | 6 s depois de um grupo acordar | Acorda mais um grupo do mesmo quarteirão, uma vez só | Vencer antes dos 6 s evita. Casal e aldeia não têm |
| **4. Chefe** | Último quarteirão tomado | Sai na praça com 3 de guarda; chama um grupo ao perder parte da vida | Morrer aqui repõe o chefe inteiro |
| **5. Dobre** | Chefe caído, Venâncio a 3 m do centro, botão Corpo | Ele toca a campainha; a barra enche com ele dentro do círculo, e mais depressa com lacaios, enquanto vêm 1 a 3 ondas | Abaixo |

- **Defensores são finitos.** Os de fora do quadro esperam em casa e saem por porta a 9 m ou mais, quando restam 2 do grupo; por grupo, até 3 pessoas saem de casa nas vilas grandes (Etapa B).
  As ondas do dobre são os últimos.
- **Dobre:** ele sozinho faz 60% do ritmo; dos lacaios contam só os que ele ergueu. Com 2 no círculo no casal, 3 nas vilas, enche em 14, 20 ou 26 s na fatia; mais lacaios
  aceleram até 1,5 vez. Sem nenhum, cai meio segundo por segundo, nunca abaixo de zero. O Venâncio pode sair do círculo e lutar.
  Se ele morrer, a barra zera, mas o chefe não volta.
- **Tomada** = dobre completo. Quem sobrou vira as costas, corre e some em 3 s.
- **Dá:** +1 conta, experiência, peça de equipamento à escolha entre 3, marco com viagem rápida, e a escolha da cidade.

### A escolha da cidade (uma vez por lugar)
| | Tributo | Arrancar os nomes |
|---|---|---|
| Ganha | 1 lacaio a cada 60 s (até 3, que ficam **de guarda** até ele os levar) e 1 item a cada 240 s (guarda 2) | +12 de calor máximo e +1 ponto, já |
| Custa | Pode ser retomada | F de todo o mundo +1 para sempre; o lugar fica vazio |
| Na tela | Gente cinzenta parada às portas, luz verde-água nas janelas | Portas abertas, nenhuma luz |

### Retomada: a guerra viva (construída; manda `resistencia.md`)
Quem foge das cidades junta-se no mato, arma-se e marcha. Ele decide se apaga o fogo da reunião, corta a marcha na estrada,
defende a praça ou deixa cair.
- **Perde-se:** a cidade, com marco, viagem, chão frio, tributo e guarda, até reconquistar. A **última** cidade dele nunca cai.
- **Nunca se perde:** contas do exército, ponto, calor, peça escolhida, nem o "O vale é seu".
- **Guarda:** os lacaios do tributo ficam a defender a praça até ele os levar; também pode deixar dos seus.
- **Prêmio:** fogo apagado 3 peças; praça defendida, com ele lá, 1 marcada; última reunião 2, uma lavrada.
- **Calar o vale:** com as três cidades, apagar o último fogo dá 10 min de trégua. Depois chega gente nova, sem fim.

## 7. Corrupção
- **No lugar:** cada quarteirão espalha a sua parte, até 80%; o dobre leva a 100% e passa 18 m da borda. A mancha cresce em 4 s
  a partir do marco: terra cinza, folha seca, janela âmbar que vira verde-água.
- **No mundo:** peso dos lugares tomados sobre o total (na fatia: 1, 3 e 5). O céu muda em 0, 10, 40 e 100%: outono, tarde sem
  sol, lusco-fusco e noite dos nomes. A noite nunca esconde inimigo: machado e foice continuam legíveis.

| Onde | Ganho | Custo |
|---|---|---|
| **Chão frio** (tomado) | Lacaio recupera 2 de vida por segundo; erguer é de graça | Colher rende metade |
| **Mundo corrompido** | Erguer custa até 50% menos | Corpo dá até 30% menos calor, em qualquer lugar |

A tentação: quanto mais ele conquista, menos calor sobra no mundo, e mais ele depende dos mortos.

## 8. Dificuldade
**F = o maior entre (n + força do tipo + nomes arrancados) e (maior F já tomada + 1).** Assim, em qualquer ordem, a próxima
cidade é sempre mais forte que a anterior. F só muda na conquista, nunca durante uma luta.

| O que cresce | Conta | Por que não vira esponja |
|---|---|---|
| Vida | × (1 + 0,17 F) | Acompanha o dano esperado: 4 ou 5 golpes no Cepo, sempre |
| Dano no Venâncio | × (1 + 0,36 F), medido com as defesas | Ele cai em cerca de 6 golpes do Cepo, sempre |
| Dano em lacaio | × (1 + 0,21 F) (Etapa B) | Lacaio aguenta 3 |
| Defensores | × (1 + 0,16 n) | São os refugiados das cidades tomadas |
| Grupo | Bandos de 7 a 12 no campo; nas vilas, 10 com 0 conquistas, 18 com uma, 24 com duas | Mais gente fraca, não mais vida |

**O que aperta de verdade é o comportamento:** a defesa de cada cidade (`defesas.md`) e, em qualquer lugar:

| F | Entra |
|---|---|
| 1 | Capataz, que manda de trás; Forcado e Padeira; elites de bando |
| 2 | Miliciano, Corredeira, Arqueira e Rezadeira, que cura os seus e solta lacaios |
| 3 | Elites com dois poderes |

**Conquistas 1 a 10**, na ordem prevista, com tributo sempre. Nível e equipamento vêm da experiência e das quedas simuladas. A
parte da fatia 3 em diante é previsão, a refazer com medida.

| # | Lugar | F | Nível | Contas | Vida do Cepo | Golpes no Cepo (preso) | Na Restolha | Lacaio no Cepo | Cepo derruba o Venâncio | Restolha derruba | Cepo derruba lacaio | Grupo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Casal | 0 | 2 | 3 | 60 | 4 (2) | 2 | 5 | 6 | 16 | 3 | 2 a 4 |
| 2 | Vila de ponte | 2 | 4 | 5 | 80 | 4 (2) | 2 | 6 | 6 | 15 | 3 | 3 a 5 |
| 3 | Vila de mercado | 4 | 6 | 6 | 101 | 5 (3) | 3 | 6 | 6 | 14 | 3 | 4 a 6 |
| 4 | Aldeia | 5 | 8 | 7 | 111 | 5 (3) | 3 | 6 | 6 | 15 | 3 | 4 a 5 |
| 5 | Vila de ponte | 6 | 9 | 7 +1 | 121 | 5 (3) | 3 | 6 | 6 | 15 | 3 | 4 a 6 |
| 6 | Vila de mercado | 7 | 10 | 7 +2 | 131 | 5 (3) | 3 | 6 | 6 | 15 | 3 | 5 a 7 |
| 7 | Aldeia | 8 | 12 | 7 +3 | 142 | 5 (3) | 3 | 6 | 6 | 15 | 3 | 4 a 5 |
| 8 | Vila murada | 9 | 12 | 7 +4 | 152 | 5 (3) | 3 | 6 | 6 | 14 | 3 | 5 a 6 |
| 9 | Vila murada | 10 | 14 | 7 +5 | 162 | 5 (3) | 3 | 6 | 6 | 16 | 3 | 6 a 7 |
| 10 | Cidade | 12 | 16 | 7 +6 | 182 | 5 (3) | 3 | 6 | 6 | 15 | 3 | 6 a 7 |

## 9. RPG

### Controles
Direcional à esquerda. À direita, **Atacar** (segurar repete) e **quatro botões**: **Corpo** e três habilidades.
**Corpo:** toque ergue; segurar 0,3 s colhe, com o anel do botão enchendo. No teclado: espaço, E, Q, 1, 2, 3. Mapa e bolsa ficam no canto e pausam.

### Níveis
Subir do nível L pede 45 × L^1,5 de experiência: 45, 127, 234, 360, 503, 661, 833, 1018. Cada nível dá +6 de calor máximo,
+6% de dano, +7% de vida e +6% de dano dos lacaios, 1 ponto, e devolve metade do calor. A fatia termina perto do nível 8 (máximo 9).

**Ponto:** um grau numa habilidade aberta (3 graus, o primeiro vem de graça) ou num treino (5 graus de 8%): **Ossos fortes**
(vida do lacaio), **Fio novo** (dano do lacaio), **Mão pesada** (dano do Venâncio).

### Habilidades (seis; leva três)
| Habilidade | Nível | Animação | Efeito no grau 1 | Recarga | Paga com |
|---|---|---|---|---|---|
| **Toque de avançar** | 2 | `cast` | Exército corre ao ponto mirado (até 10 m), 4 s com +100% de dano (Combate) | 12 s | Nada; exige 1 lacaio |
| **Estalar ossos** | 3 | `cast` | O corpo que apanha mais gente estoura, a até 12 m: 16, 20 ou 24 de dano em volta | 1,5 s | Um corpo do chão |
| **Cortejo** | 5 | `summon` | Ergue de uma vez todo corpo a até 7 m; os que passam das contas (até 2, Combate) duram 12 s | 30 s (Combate) | 20 de calor |
| Vala aberta (fatia 3) | 7 | `summon` | Mãos prendem quem está num círculo de 3 m por 2 s | 18 s | 10 de calor |
| Mortalha (fatia 3) | 9 | `cast` | Por 3 s, o golpe no Venâncio vai para o lacaio mais perto | 22 s | Lacaios |
| Sopro frio (fatia 3) | 11 | `cast` | Cone de 5 m: 22 de dano e 30% mais lento por 3 s | 10 s | 12 de calor |

- **Efeito** aos 0,50 s (`cast`) e 0,79 s (`summon`) (Combate). Apanhar antes interrompe e não gasta nada nem conta recarga; depois, não tropeça.
- **Mira:** o inimigo mais perto na frente; sem alvo, 6 m à frente. O dano sobe com o dano do Venâncio.
- **Recusa** (som seco, nada gasto): sem lacaio, sem corpo ou se o calor ficaria abaixo de 1.

### Itens
Seis encaixes. **O nível do item é o visual do kit** (0 é o traje de hoje); as peças se misturam.

| Encaixe | Atributo fixo por nível do item |
|---|---|
| Arma | +12% de dano |
| Peito | +10 de calor máximo |
| Cabeça | +6% de dano dos lacaios |
| Braços | +6% de vida dos lacaios |
| Pernas | 2% menos dano recebido |
| Pés | 3% menos recarga |

- **Raridade** = quantos atributos extras: Simples 0 (60%), Marcado 1 (28%), Lavrado 2 (10%), Relíquia 3 (2%). Extras sorteados sem
  repetir entre 8: calor, dano, vida e dano de lacaio, dízimo, colheita, recarga e experiência.
- **Queda:** 6% por inimigo que o bando vale, sorteados no fim dele; 35% por capataz ou chefe; certa na elite de bando; e os baús. **Luz e som contam a raridade:** a Comum só soa; a Mágica tem feixe baixo e dois toques; a Rara, feixe alto e três; a Lendária, coluna com aro, sino grave e um losango no minimapa até ser apanhada. Nível pela conquista: 1, 2, 2 e depois 3. Na fatia, perto de 20 itens.
- **Prêmio da 1ª, 2ª e 3ª conquista:** nível 1, 2 e 3. Isso garante ver os três kits em qualquer ordem.
- **Bolsa:** 12 espaços, sem peso. Pega ao passar a 1,5 m. Tocar compara com o vestido, com seta verde ou vermelha; tocar de novo
  veste. Um botão "desfazer" dá experiência. Bolsa cheia: o item fica no chão 90 s (no máximo 6; some o mais antigo de menor raridade).

### Morte e save
- **Morte:** perde **todo o exército** e 10% da experiência já feita no nível atual (nunca desce de nível). Itens ficam. Volta com calor
  cheio no último marco, em menos de 2 s, e o ossário refaz 3 lacaios. O painel diz quem o derrubou.
- **Save automático**, um só: a cada 20 s fora de luta e em quarteirão, conquista, nível, item, viagem e app escondido. Quem fecha
  no meio da luta volta ao último marco. Save ilegível: guarda cópia e começa de novo, avisando. O save da fatia 1 com o kit 1 vira a peça de peito nível 1.

### Vitória da fatia e fim
Conquistar os três lugares mostra "O Vale do Ermo é seu": tempo, nível, mortes, corrupção. O jogo **continua**:
a guerra segue com a última reunião, a trégua e as levas. Também dá para recomeçar com outra semente.

## 10. Elenco
Todos saem de dois modelos. Muda o tom da roupa (multiplica a cor, sem verde-água), a escala (até 8%), os números e o comportamento.
Vida e dano na F 0.

| Quem | Modelo | Vida | Dano | Escala, tom | O que faz | Fraqueza |
|---|---|---|---|---|---|---|
| **Cepo** | Estêvão | 60 | 18 | normal | Vai no Venâncio | Machado preso: dano em dobro |
| **Restolha** | Constança | 30 | 7 (20 em lacaio) | normal | Caça lacaio | Qualquer golpe a interrompe |
| **Miliciano** | Estêvão | 75 | 20 | 3%, azul-cinza | Procura lacaio, não hesita nem recua | Machado preso |
| **Corredeira** | Constança | 24 | 10 | −4%, barro | Dá a volta no exército e vai no Venâncio | Pouca vida |
| **Lobo** | Lobo | 18 | 7 (9 em lacaio) | três pelagens | Rápido, em matilha, vai no Venâncio | Pouca vida. O corpo estoura e dá mana, **mas não se ergue** |
| **Rezadeira** | Dórdia | 30 | 7 | normal | Fica a 5,5 a 7,5 m, com os escudos no meio. **Cura** até 4 feridos a 6,5 m e **chama pelo nome**: solta o lacaio mais perto em 7 m | Qualquer dano interrompe |
| **Capataz** (elite) | Soeiro | 120 | 21 | 6% | Manda **de trás**, a 4 a 5,5 m, enquanto tem 3 à volta. **Ordem:** por 6 s os seus batem mais seguido e sem medo, e três correm logo | Derrubá-lo: o bando para 1,2 s a olhar |
| **Elite de bando** | quem for | × 10 até à força 2, 13 na 3, 19 na 4 (ao menos 420) | × 1,25, e espera metade entre dois golpes | 20% maior | Um ou dois poderes (seção 5) | O poder diz como |
| **A Caseira** (chefe, casal) | Constança | 150 | 11 | 5%, palha | Não tropeça ao atacar; chama um grupo com metade da vida | Sozinha contra 3 lacaios |
| **Estêvão Gil** com **Constança Gil** (Vilar) | os dois | 360 e 90 | 25 e 12 | 6%, normal | Dupla: quando um cai, o outro ataca mais | Machado preso; escolher quem cai primeiro |
| **O Almotacé** com **Domingos** (Pedralva) (Etapa B) | Estêvão e Domingos | 480 e 215 | 28 e 14 | 8%, vinho | Ordem com 10 m e dois chamados de grupo; Domingos é o par de elite | Estalar o cerco dele |

O chamado pelo nome vem da história: um nome certo solta um lacaio. É o único efeito à distância até Sancha e Afonso chegarem.
Mécia, Lopo e os outros da vila não aparecem: não têm modelo.

## 11. FATIA 2: Vale do Ermo

### Mapa
O início é o mosteiro, ao sul, com marco e ossário. O rio corta o vale de leste a oeste.

| Lugar | Tipo | Centro (x, avanço) | Caminho a partir do mosteiro |
|---|---|---|---|
| **Mosteiro** | marco | 180, 25 | |
| **Casal do Souto** | casal, 56 × 56 m | 80, 55 | 79 m, 20 s, sem cruzar o rio |
| **Vilar do Ermo** | vila de ponte, 120 × 70 m | 270, 140 | 120 m, 30 s, até a ponte |
| **Pedralva da Feira** | vila de mercado, 100 × 90 m | 95, 180 | 178 m, 45 s, pelo passadiço até a porta do nascente; ou pelo vau, depois do casal |

- **Ponte antiga:** o trecho de 42 m da fatia 1 entra inteiro em Vilar (posição = antiga + 270 em x, + 81 em avanço), com estrada, ponte, as
  duas lenhas (agora tranqueiras de 120 de vida) e o largo como primeiro quarteirão. Os grupos antigos saem; valem os sorteados.
  A terceira tranqueira fecha o lado do poente, por onde chega a estrada de Pedralva.
- **Começo que ensina:** a ronda da estrada do casal tem 1 Restolha a 12,5 m no primeiro jogo; ao erguê-la, o ossário dá mais 2 (Etapa B).
  Um aviso curto por ação nova, na primeira vez, sem parar o jogo.

### Qualquer ordem funciona (simulado, misturar, pior quarteirão)
| Ordem | F | Vence |
|---|---|---|
| Casal, Vilar, Pedralva | 0, 2, 4 | 100, 99, 89% |
| Casal, Pedralva, Vilar | 0, 3, 4 | 100, 88, 97% |
| Vilar, Casal, Pedralva | 1, 2, 4 | 97, 100, 89% |
| Vilar, Pedralva, Casal | 1, 3, 4 | 97, 98, 100% |
| Pedralva, Vilar, Casal | 2, 3, 4 | 46, 99, 100% |
| Pedralva, Casal, Vilar | 2, 3, 4 | 46, 100, 97% |

Pedralva primeiro é para quem quer sofrer; o mapa avisa "perigoso", e cada quarteirão tomado fica tomado.

### Tempo previsto
| Parte | Minutos |
|---|---|
| Luta nos três lugares (406 s simulados, vezes 1,3, a diferença para o medido na fatia 1) | 9 |
| Encontros no campo (4) e uma retomada | 3,5 |
| Andar entre lugares e dentro deles | 3,5 |
| Mapa, bolsa, nível, escolhas | 2 |
| Uma ou duas mortes, tranqueiras, espera do ossário | 2 |
| **Total** | **20** |

Pedaços: Casal 3 min; Vilar 5 (três quarteirões); Pedralva 7, em dois pedaços, com marco em cada um dos quatro quarteirões.

### Teto de peso
**No máximo 63 figuras: 7 lacaios, 40 inimigos e 16 corpos** (24 inimigos no começo; o aparelho que aguenta sobe a 40). Um corpo que se ergue troca de lugar, e a conta não muda.
Gente cinzenta parada (até 3 no quadro) só aparece sem luta e conta nas 18.

Medido com 40 vivos: 111 desenhos e 209 mil triângulos (`tecnica.md`). A conta de baixo é a previsão antiga, com 18 figuras.

| No pior quadro | Desenhos | Triângulos |
|---|---|---|
| Venâncio com a mistura de kits mais pesada, e a sombra | 43 | 107,7 mil |
| 18 figuras e as sombras | 36 | 93,6 mil |
| Cenário, em blocos de 20 m, casas iguais juntas | 45 | 45 mil |
| Interface, anéis, itens no chão, efeitos | 20 | 1 mil |
| **Total** | **144 de 150** | **247 mil de 250 mil** |

Página: hoje 40 MB, com teto de 50. Entram os kits 2 e 3. Se passar, sai primeiro o visual base das peças que o kit 1 cobre, depois o kit 3.

### Fica fora
Outras regiões e os tipos aldeia, murada e cidade (só os números existem); habilidades 4 a 6; kits 4 a 6; ataque à distância; loja, dinheiro
e forja; missões e falas; interior de casa; ordens por lacaio; mais de um save; montaria; som novo por lugar.

### Se apertar, corte nesta ordem
Primeiro os cortes de `defesas.md`, seção 7; depois item do tributo, Corredeira, ceifa. O passadiço agora serve à volta de Vilar: não corte. **Não corte:** exército, dobre, corrupção na tela, qualquer ordem, save.

### Ordem de construção sugerida
1. Mundo com terreno em grade, os três lugares sorteados e câmera em beco. 2. Tranqueira, quarteirão, chefe e dobre no casal.
3. Exército de 7 e números novos; medir com o piloto. 4. F, variantes, níveis e habilidades. 5. Corrupção e itens. 6. Mapa, viagem, save, retomada.

## 12. Mudanças pedidas em `regras.json` (o Programador aplica)

| Campo | De | Para |
|---|---|---|
| `erguer.custo_calor` | 15 | 8 |
| `inimigos.cepo.calor_do_corpo` | 35 | 20 |
| `inimigos.restolha.calor_do_corpo` | 20 | 12 |
| `lacaio.vida` | 45 | 65 (Combate) |
| `lacaio.dano` | 10 | 5 (Combate) |
| `lacaio.ritmo_ataque` | 1,0 | 1,2 (acerto em 0,53 s) |
| `lacaio.raio_de_busca`, `coleira`, `perdido_distancia` | 6, 9, 12 | 8, 12, 16 |
| `corpo.dura_s` | 14 | 18 |
| `limites` (inimigos, lacaios, corpos, cenário) | 14, 7, 15 e 45 mil | Os mesmos de `mundo.json` |
| `kits.*.calor_maximo_extra` | 0 e 20 | Sai: vale `rpg.json` |
| `bairros.ponte.grupos`, `premio_kit` | da fatia 1 | Fora de uso; zonas e passagens ficam |

**Avisos:**
- `Terreno` só conhece faixas em fila: o mundo pede grade ou malha de caminho, para lacaio e camponês contornarem casa.
- Beco de 2,4 m e 7 lacaios: em fila, sem empurrar o Venâncio, e com a separação menor quando não couber.
- 19 esqueletos vivos ao mesmo tempo nunca foram medidos no celular. **Meça isso antes de tudo.** Se travar, o corte é de inimigos (8 para 6), não de lacaios.
- Inimigo a mais de 28 m dorme e não é desenhado; a cidade não cria os 52 de uma vez.
- O piloto precisa aprender a fazer o dobre, quebrar tranqueira e usar habilidade.

**Se o equilíbrio medido fugir** das metas, siga a ordem de ajuste de `defesas.md`, seção 6.

## 13. Critérios (sim ou não)
1. Do mosteiro dá para andar até os três lugares sem tela de carregamento e tomá-los em qualquer ordem.
2. Os três lugares têm 5, 32 e 78 casas, e a mesma semente gera sempre o mesmo mapa.
3. O golpe do Venâncio e o do lacaio ferem a tranqueira, e ela abre quando a vida acaba.
4. O dobre avança com o herói sozinho no círculo, mais rápido com lacaios, e recua com a praça vazia.
5. Cada conquista dá uma peça à escolha entre 3; o limite de lacaios vem do nível, e no 10 há 7 de pé.
6. O piloto mediano que só colhe, mesmo usando o ossário, não conquista nenhum lugar; o que mistura cumpre as metas de `defesas.md`, seção 6.
7. A F de cada conquista é maior que a da anterior nas seis ordens possíveis.
8. Tomar um quarteirão muda a cor do chão e das janelas dele; tomar os três muda o céu.
9. No chão tomado, erguer não gasta calor, e o lacaio ferido recupera vida.
10. A Rezadeira cura os seus, ou solta um lacaio, se ninguém a ferir a meio; ferida antes, não faz nem uma coisa nem outra.
11. As três habilidades funcionam no toque, têm recarga visível e são recusadas sem gasto quando falta lacaio, corpo ou calor.
12. Vestir peças dos kits 1, 2 e 3 misturadas muda o modelo e os números, e a mudança continua depois de fechar e abrir.
13. Morrer tira o exército e devolve o controle no último marco em menos de 2 s, com itens, nível e quarteirões tomados.
14. Com 7 lacaios, 40 inimigos e 16 corpos na praça de Pedralva, o quadro fica em até 150 desenhos e 250 mil triângulos, e a página em até 50 MB.

## 14. Encomendas ao Estúdio de Personagens, por prioridade

| # | O quê | Por quê | Trava a fatia 2? |
|---|---|---|---|
| 1 | **Venâncio leve com os kits:** até 30 mil triângulos e 8 desenhos | Dobra o exército: de 7 para 14 lacaios, e de 8 para 14 inimigos | Não |
| 2 | **Sancha, a Garça** (`idle`, `walk`, `run`, `attack`, `hit`, `alert`, `death`) | Primeira arqueira: obriga a mandar o exército. O que mais muda a luta | Não |
| 3 | **Martim, o Vara** (só falta animar) | Alcance longo; terceiro corpo na multidão, o mais barato de obter | Não |
| 4 | **Maria, a Fornada** (só falta animar) | Ocupa a rua inteira: feita para beco; chefe | Não |
| 5 | **Domingos, o Cravo** (só falta animar) | Puxa a arma do lacaio; defensor de tranqueira | Não |
| 6 | **Afonso, o Pedrisco** | Segundo à distância, que foge | Não |
| 7 | Guiomar, a Tranca; Pero, o Moinha (só falta animar); Catarina, a Rã | Variedade | Não |
| 8 | Lacaio com 2 ou 3 capas diferentes, no mesmo peso | Exército de 7 iguais fica repetido | Não |
| 9 | Estêvão: ataque que erra. Os dois: andar de costas | Hoje o jogo disfarça | Não |
