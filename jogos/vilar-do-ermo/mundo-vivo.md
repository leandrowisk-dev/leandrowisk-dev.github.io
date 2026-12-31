# Vilar do Ermo: o mundo vivo

> **A guerra saiu (2026-12-27):** a vila inimiga é fortaleza que se vence uma vez, para sempre, e vira lugar seguro. Onde aqui se lê retomada, tributo, arrancar os nomes, coluna, guarda, trégua ou leva, não há mais nada no jogo. Manda `revisao/d4/mapa.md`.

O que há fora das cidades. Números em `projeto/dados/locais.json`; luta e cidades seguem no `gdd.md`. Toda criatura vem do
Estúdio de Personagens (`encomendas.md`). Paisagem, construções, clima, sons e regras são daqui.

**A ideia em uma frase:** o jogador sai da estrada para ficar mais forte, enquanto cada lugar pede uma habilidade
diferente e a terra vai morrendo atrás dele.

**Regras que valem para tudo**
- Nenhum lugar é "mate todos". Cada um tem uma atividade própria, de 15 s a 1 min 30 (calabouço: 4 a 6 min).
- Nada disso é obrigatório para conquistar cidade.
- O necromante é o vilão, mas sem sangue nem maldade à toa. Animal de camponês nunca morre: foge.
- Tudo se faz com o polegar, o Atacar e o botão Corpo. Nenhum botão novo.

## 1. Paisagens
| Paisagem | Chão e relevo | Plantas | Luz, clima e som | Muda no jogo | Corrompida |
|---|---|---|---|---|---|
| **Centeio e pousio** | Terra lavrada, muros baixos, plano | Centeio, restolho, medas | Aberta; vento na palha, enxada ao longe | Gente em rotina vê o Venâncio e corre para avisar | Palha cinza, deitada para o lado do mosteiro |
| **Castanhal** | Folha e ouriços, ladeira suave | Castanheiros largos | Luz manchada; folha pisada | Troncos quebram a visão: acordam 20% mais tarde | Copa nua, tronco claro |
| **Várzea** | Lama e erva alta, baixa | Salgueiro, amieiro, junco | Neblina rente; água | 6% mais lento que em outro campo; o rio dá e tira passagem | Junco cor de cera |
| **Charneca** | Pedra solta e urze, alta e aberta | Urze, tojo, giesta | Céu grande, vento constante | Veem de 20% mais longe, dos dois lados | Urze preta, sem flor |
| **Serra de pedra** | Granito, lajes, degraus | Líquen, um carvalho torto | Luz fria, eco; neve na fatia 3 | Passagens estreitas; pedra que rola | Geada que não derrete |
| **Mata fechada** (fatia 3) | Raiz e musgo, fundo de vale | Carvalho, azevinho, feto | Verde-escura; galho que estala | Acordam 40% mais tarde: emboscada para os dois | Silêncio total |
| **Paul**, o pântano (3) | Água rasa e ilhas | Tábua, junco alto | Névoa baixa; rãs | 28% mais lento fora dos tufos; caminho de tufos | As rãs calam, a água para |
| **Vinha e olival** (4) | Terra vermelha, fileiras | Cepa, oliveira | Quente e baixa | Fileiras viram corredores: bom para segurar grupo | Folha presa, sem cair |
| **Sobreiral** (4) | Erva rala, ondulado | Sobreiro sem casca | Dourada, longa | Sem atraso fora da estrada: terra de rondas longas | Tronco cinza |

| Região | Paisagens | Marca que só ela tem |
|---|---|---|
| **Vale do Ermo** (fatia 2) | Centeio 47%, charneca 18, castanhal 14, várzea 13, serra 7 | O mosteiro à vista, a estrada roçada |
| **Serra dos Castanheiros** | Castanhal, mata, serra de pedra, charneca | Casal de Cima, a aldeia vazia da Sancha; fojos |
| **Ribeira das Barcas** | Várzea, paul, mata | O rio largo como estrada: barcas |
| **Terra do Bispo** | Vinha e olival, sobreiral, serra de pedra | Terra rica e vigiada, criptas |

As paisagens se misturam numa faixa de 8 m. Cada uma tem chão, 3 plantas, 1 pedra e 1 som de fundo próprios.

## 2. Lugares para explorar
17 tipos. "Frio" é o que muda quando a cidade dona do lugar é tomada: o lugar fica mais fácil ou diferente, nunca inútil.

| Lugar (raio) | Por que ir | O que se faz | Risco | Frio | Fatia |
|---|---|---|---|---|---|
| **Cemitério** (8 m) | 1 reforço da classe (Necromante: lacaio de elite) | **Memória:** a campainha acende covas em ordem; pisar nelas na mesma ordem: 3, 4 e 5 covas | Errar chama 2 inimigos; 3 erros fecham por 4 min | Cada cova fica acesa mais tempo | 2 |
| **Anta de pedra** (9 m) | Item Lavrado | **Pesos:** 3 lajes em baixo ao mesmo tempo. A que o herói pisa fica 14 s; um lacaio deixado nela segura-a sempre | Um grupo vem tirar os lacaios das lajes | Bastam 2 lajes | 2 |
| **Moinho** (8 m) | +20% de dano por 3 min (dos lacaios, ou do herói se a classe não os tem) | **Compasso:** abrir a comporta e tocar Atacar quando a marca da mó passa, 3 vezes seguidas | 3 erros trazem o moleiro | Folga maior no compasso | 2 |
| **Carvoaria** (9 m) | Calor acima do máximo, até +60 | **Ganância:** quanto mais tempo junto ao forno, mais calor e mais gente vendo a fumaça | Ondas aos 5, 10 e 16 s | Metade do calor, ninguém vem | 2 |
| **Ermida** (9 m) | +5 de calor máximo para sempre | **Sozinho:** o exército não entra; apagar 5 velas antes que a primeira reacenda (12 s) | Perde 2 de calor por segundo, com um guarda | O exército entra, sem perda | 2 |
| **Pedreira** (11 m) | Uma arma | **Isca:** as pedras caem onde ele está; parar junto do veio, sair, e a pedra o quebra | 15 de dano nele, 30 no lacaio, 40 no inimigo | Sem guardas | 2 |
| **Arraial da vigia** (9 m) | Item Lavrado | **Furtivo:** andar devagar faz o exército esperar na borda; fugir do olhar da ronda e abrir o baú em 3 s | Acordou: luta com 5, e o item é só Marcado | Menos vigias | 2 |
| **Encruzilhada com cruzeiro** (6 m) | Trocar o que sobra | **Escolha:** 1 de 3 trocas: 2 lacaios por item, 5 de calor máximo por 1 ponto, ou peça por peça | É para sempre | Uma quarta oferta | 3 |
| **Fojo do lobo** (14 m) | Lobo de osso | **Encurralar:** levar a matilha pelos dois muros até o poço | A matilha dá a volta | Mais lobos | 3 |
| **Castro**, o forte antigo (16 m) | Item Lavrado e mapa aberto em 120 m | **Subir sob ataque:** 3 anéis de muro, com pedras rolando | 8 a 10 defensores no alto | Ninguém rola pedra | 3 |
| **Pombal** (6 m) | Adia a próxima retomada em 4 min | **Impedir recado:** 3 pombas saem, 7 s entre elas; fechar a abertura certa | Pomba solta deixa uma cidade avisada | As gralhas dele mostram as rondas | 3 |
| **Casa fechada da peste** (5 m) | 2 nomes e um item | **Procurar:** 2 pistas dizem em qual dos 5 cantos está | Mexer no errado acorda a vizinhança | Uma pista a mais | 3 |
| **Embarcadouro** (8 m) | Cruzar o rio largo; viagem rápida | **Travessia:** segurar a corda enquanto atiram da margem | O exército vai em dois grupos | Sem ondas | 3 |
| **Berrão**, o porco de pedra (4 m) | Baú enterrado | **Enigma:** seguir para onde ele olha e cavar no sinal certo | Cavar perto demais da estrada | Um rasto no chão | 3 |
| **Mina velha**, dos romanos | 2 itens, um deles acima do nível | **Calabouço de luz:** ele só vê 7 m; acender candeias mostra o caminho e a ele | Escuro com grupos à espreita | Mais candeias | 3 |
| **Gruta** | Urso de osso | **Calabouço de água:** a água sobe a cada 25 s; correr de laje em laje | Urso no fundo | A água baixa antes | 3 |
| **Cripta** | Relíquia garantida | **Calabouço de ordem:** ler 4 lápides e abrir as salas na ordem das datas | Porta errada solta um grupo | 3 lápides | 3 |

**Quantos por região**
| Região | Hectares | Lugares | Tipos diferentes | Por hectare | Lista |
|---|---|---|---|---|---|
| Vale do Ermo | 9,1 | 7 | 7 | 0,8 | 1 de cada tipo da fatia 2 |
| Serra dos Castanheiros | 14,7 | 12 | 9 | 0,8 | 2 carvoarias, 2 fojos, 2 casas, anta, pedreira, castro, berrão, mina, gruta |
| Ribeira das Barcas | 18,7 | 14 | 9 | 0,7 | 3 moinhos, 3 barcas, 2 encruzilhadas, cemitério, arraial, casa, pombal, gruta, cripta |
| Terra do Bispo | 23,5 | 18 | 10 | 0,8 | 3 ermidas, 3 pombais, 2 arraiais, 2 encruzilhadas, 2 berrões, 2 criptas, cemitério, castro, mina, pedreira |

**Interiores:** casa fechada (uma sala) e os três calabouços. Os outros ficam a céu aberto.

**Calabouço:** cena própria, 3 a 7 salas de 12 a 18 m, montadas com semente. O exército entra. Força 1 acima do campo; mesmo teto
de 18 figuras. A última sala tem um atalho para a saída. Morrer devolve à porta. As salas se refazem em 20 min; o prêmio grande
é uma vez só.

**Casos de borda**
- **Botão Corpo:** se há corpo ao alcance, ele vale primeiro; o objeto do lugar vem depois.
- **Sair a mais de 12 m** zera a atividade, sem castigo. Dá para tentar de novo em 20 s.
- **Lacaio que cai na laje:** a tampa espera 3 s por outro. Ela sempre abre por dentro: ninguém fica preso.
- **Poucos lacaios:** a anta recusa com som seco e mostra quantos faltam; o ossário do mosteiro dá 3.
- **Já com 2 de elite:** o cemitério dá um item Marcado.
- **Ermida** para de tirar calor em 1; quem mata é o guarda, nunca o lugar.
- **Pedra e brasa** contam para inimigos também: usar isso é jogar bem.
- **Força do campo:** vida e dano dos guardas e das pedras sobem com o número de conquistas. Todo lugar dá 25 de experiência.

## 3. Segredos, eventos, tempo e gente
### Segredos
- **Nomes que ninguém anotou** (16 no vale): cruzes, lápides e soleiras com nomes de mortos da peste. Ele para 1,2 s e copia no
  livro. A cada 4, +3 de calor máximo (no vale, +12). É a tentação do personagem: "Eu anoto."
- **Lugar escondido:** nenhum dos 17 tipos aparece no mapa até chegar a 30 m. Antes disso há uma pista à vista: fumaça, sino,
  pedra em pé, luz de vela.
- **Trilha falsa:** muro de campo com uma falha leva sempre a algo (nome, baú ou lugar). Nunca a nada.

### Eventos (um por vez, a cada 3 a 5 min, a 30 a 45 m dele)
| Evento | O que acontece | A escolha | Fatia |
|---|---|---|---|
| **Enterro** | 4 pessoas andam devagar até uma cova | Seguir de longe, sem lutar: 1 nome e 1 lacaio. Atacar: luta comum | 2 |
| **Feira em viagem** | 5 pessoas puxam um carro de mão com baú | Cortar o caminho em 60 s, ou perder o baú | 2 |
| **Tocha na serra** (noite) | 3 pessoas com tocha procuram um lugar | Seguir a luz mostra um lugar no mapa; atacar apaga a pista | 2 |
| **Sino no nevoeiro** | 3 toques, sem nada à vista | Achar pelo som em 45 s: um item | 2 |
| **Caçada** | 4 pessoas e cães atrás de um javali | Deixar os dois lados se cansarem | 3 |
| **Rebanho em mudança** | Um pastor e ovelhas fecham a estrada | Esperar, contornar, ou espantar e ser ouvido | 3 |
| **Queimada** | Uma linha de fogo atravessa a charneca | Usá-la contra quem persegue | 3 |
| **Romaria** | 8 pessoas a caminho da ermida | Muitos corpos, muito risco | 4 |

Com a guerra viva, encontros de estrada voltam sempre, **menos na trégua**, quando a estrada fica vazia. Lugar frio acompanha a dona:
se a cidade cai, ele deixa de ser frio até a reconquista. Eventos que mudam o mapa: `eventos.md`.

Evento não começa durante luta, dobre, retomada ou atividade, e some se ele se afasta 60 m.

### Dia e tempo
- **Dia de 12 min.** A noite começa com 25% do dia e cresce com a corrupção: com o mundo tomado, é sempre noite. A luz do
  `mundo.json` (outono até noite dos nomes) continua mandando na cor; a hora só clareia ou escurece por cima.
- **Noite:** a gente se recolhe, as rondas levam tocha vista a 25 m, e acordam 20% mais tarde. Inimigo nunca fica abaixo de 45% de luz.
- **Tempo** troca a cada 4 a 7 min, nunca em luta: limpo, **nevoeiro** (acordam 30% mais tarde; os sons guiam), **chuva** (apaga
  tocha, carvoaria rende metade), **trovoada** (fatia 3: raio marcado no chão, em árvore isolada) e **neve** (3: só nas alturas).
- Tudo somado, o inimigo acorda sempre entre 6 e 12 m.

### Gente em rotina
- Lavram, ceifam, carregam lenha. Até 1 por ponto e 3 no quadro, só sem luta. Não lutam, não apanham e não dão corpo.
- **Veem o Venâncio a 14 m:** `alert`, largam o trabalho e correm para a cidade livre mais perto.
- **Chegaram:** por 2 min, 2 defensores da reserva já esperam na entrada. O total de defensores não muda.
- **Alcançadas** (1 s a 1,5 m): calam-se de medo e voltam para casa sem avisar. Ele corre mais que elas.
- Cidade tomada: a mesma gente fica parada e cinzenta. Região toda tomada: campo vazio, enxada em pé.

## 4. Animais
**Regra do peso:** vida ambiente só existe sem luta. Inimigo acordou, ela foge e some em 2 s. Assim o pior quadro da luta não muda.

### Ambiente
| Animal | Onde | O que faz | Papel | Corrompido | No quadro |
|---|---|---|---|---|---|
| **Gralha** | Tudo | Bando no chão; levanta a 7 m | **Aviso:** bando que levanta longe mostra gente andando | A única que fica: enche os telhados tomados | 9 |
| **Perdiz** | Centeio, charneca | Dispara do restolho | Susto; mostra atalho no muro | Some | 5 |
| **Coelho** | Centeio, charneca, sobreiral | Corre para a toca | A toca fica ao lado de um segredo | Some; toca vazia | 3 |
| **Rã** | Várzea, paul | Canta; cala quando alguém chega | Silêncio avisa de emboscada | Cala para sempre | 4 |
| **Garça** | Várzea, paul | Parada na água rasa; voa | Marca onde dá para passar | Some | 2 |
| **Raposa** | Castanhal, vinha | Olha, anda, espera | Segui-la leva a um segredo | Olhos claros; continua levando | 1 |
| **Corço** | Mata, castanhal, sobreiral | Grupo; foge aos saltos | Foge na direção contrária ao perigo | Para e olha, sem fugir | 3 |

Teto: 6 grandes e 24 miúdos, de no máximo 2 espécies miúdas. Não levam dano, não dão nada ao morrer porque não morrem.

### Animais que lutam (ocupam vaga de inimigo; números na força 0)
| Animal | Vida | Dano | Acerto | Golpes dele / no Venâncio | Comportamento | Como vencer | Ao cair | Corrompido |
|---|---|---|---|---|---|---|---|---|
| **Lobo**, 3 ou 4 | 35 | 9 | 0,40 s | 3 / 12 | Rodeia a 5 m; um entra de cada vez, no lacaio solto | Exército junto; bater quando entra | Corpo por 18 s, vira folha; pode ser erguido | Pelo cinza, não uiva, ataca todos |
| **Javali**, 1 ou 2 | 70 | 22 | 0,70 s | 5 / 5 | Risca o chão e investe 9 m em linha reta | Sair da linha: bate em árvore e fica tonto 1,5 s | Igual | Investe duas vezes |
| **Urso**, raro | 260 | 26 | 0,75 s; forte 1,10 s | 18 / 4 | Chefe de campo: patada, e queda de pé em 2,5 m | Sair no aviso; lacaio de isca | Igual | Dorme em lugar frio; acorda se o dobre toca perto |
| **Víbora** | 8 | 12 | 0,50 s | 1 / 9 | Silva 1 s antes; não sai do lugar | Desviar; lacaio não sofre | Some na pedra | Some |
| **Cão de guarda**, 1 ou 2 | 25 | 6 | 0,37 s | 2 / 17 | Late 0,8 s e acorda quem está a 14 m; depois morde | Chegar devagar, ou calar o alarme primeiro | **Não morre:** gane, foge e some | Deitado à porta do dono cinzento, sem latir |

Golpes contados com dano 15 e calor 100, sem nível nem item. O Combate confere com os números novos dele.

### Animais dos camponeses (não lutam por vontade, nunca morrem)
| Animal | Onde | Papel | Se assustado | Corrompido |
|---|---|---|---|---|
| **Ovelha e cabra**, 4 a 6 | Pasto perto de cidade | Fecham passagem; o bando que corre empurra gente | Espalham-se e somem | Pasto vazio, chocalho no chão |
| **Boi de arado** | Campo de centeio | Espantado, corre 12 m em linha e derruba quem estiver na frente, dos dois lados | Quebra a canga e vai embora | Parado, à espera de quem o chame |
| **Mula de carroça** | Carroça, feira em viagem | Se a luta demora 20 s, foge com o baú | Dispara pela estrada | Carroça parada, sem mula |
| **Galinha** | Casal, aldeia | Alvoroço denuncia quem se aproxima | Corre em volta | Some |

### Bestas que ele ergue (até 2 juntas; ocupam contas do exército)
| Besta | De onde vem | Contas | Calor | Vida / dano | Para quê |
|---|---|---|---|---|---|
| **Lobo de osso** | Lobo caído, fojo | 1 | 8 | 40 / 14 | Persegue quem foge e quem atira de longe |
| **Boi de osso** | Ossada na várzea; nunca o boi vivo | 2 | 20 | 180 / 10 (40 em tranqueira) | Arromba tranqueira, segura beco |
| **Javali de osso** (4) | Javali caído | 1 | 12 | 80 / 22 | Abre fila em beco |
| **Urso de osso** (4) | Urso caído, gruta | 3 | 30 | 320 / 34 | Um corpo que vale três |

A escolha: 3 contas são 3 lacaios que contam no dobre, ou 1 urso que no dobre conta como 1.

## 5. Densidade e diversidade
**Meta:** algo novo a cada 15 s de caminhada, nunca mais de 20 s sem nada.

**Vale do Ermo, medido por script** (pontos a cada 4 m, a 3,6 m/s, em linha reta):
| Conta | Metade dos pontos | 9 em cada 10 | Pior ponto |
|---|---|---|---|
| Só cidades, mosteiro e os 7 lugares | 3 s | 10 s | 21 s |
| Com encontros, nomes e gente em rotina | 2 s | 6 s | 13 s |

É o tempo até a coisa mais perto; quem desvia do rio leva mais. Eventos entram por cima, um a cada 3 a 5 min.

**Diversidade por região**
| | Vale | Serra | Ribeira | Bispo |
|---|---|---|---|---|
| Paisagens | 5 | 4 | 3 | 3 |
| Tipos de lugar | 7 | 9 | 9 | 10 |
| Tipos que o Vale não tem | | 6 | 6 | 6 |
| Calabouços | 0 | 2 | 2 | 3 |
| Animal que marca a região | Ovelha, gralha, cão | Lobo, urso, corço | Garça, rã, javali | Javali, mula, raposa |
| Evento que marca | Enterro | Caçada, queimada | Sino no nevoeiro | Romaria |
| Tempo que marca | Nevoeiro | Neve | Chuva | Trovoada |

Duas regiões nunca têm em comum mais de 5 tipos de lugar.

## 6. O que entra na fatia 2 (Vale do Ermo), sem criatura nova
Conferido por script contra `mundo.json`: nenhum lugar toca cidade, rio, estrada, borda ou encontro (o moinho encosta na água de
propósito), e entre dois lugares há 60 m ou mais, então só um aparece de cada vez.

| # | Lugar | Posição (x, avanço) | Paisagem | Cidade dona | Do mosteiro, em linha reta |
|---|---|---|---|---|---|
| 1 | **Covas dos Roçadores** (cemitério: 7 dos 23 homens da estrada) | 208, 57 | Centeio | Vilar | 12 s |
| 2 | **Moinho do Passadiço** | 138, 87 | Várzea | Casal | 21 s |
| 3 | **Carvoaria do Cepo** (a lenha que Estêvão vendia) | 312, 26 | Castanhal | Vilar | 37 s |
| 4 | **Ermida da Charneca** | 192, 208 | Charneca | Pedralva | 51 s |
| 5 | **Pedreira da Ponte** | 356, 125 | Serra de pedra | Vilar | 56 s |
| 6 | **Arraial da Vigia** | 22, 150 | Charneca | Pedralva | 56 s |
| 7 | **Anta da Moura** | 292, 212 | Charneca | Vilar | 61 s |

**Também entram:** as 5 paisagens do vale, os 16 nomes, 6 pontos de gente em rotina (Estêvão e Constança com ferramenta), 4 eventos, dia e
noite, nevoeiro e chuva. O mundo parece habitado por **som e rasto**: gralha e cão que só se ouvem, curral aberto, ninho, pegadas.

**Espera animal** (posições já em `locais.json`; ligar é trocar `espera_modelo`):
| Animal | Onde | O que muda |
|---|---|---|
| Lobo | 345, 205 e 352, 46 | Duas matilhas nos cantos vazios |
| Cão de guarda | Casal e Arraial | O alarme late; o furtivo fica mais difícil |
| Ovelha | 25, 85 e 165, 190 | Pastos |
| Gralha | 4 pontos | Aviso de movimento, e a marca da terra tomada |

**Tempo:** as 7 atividades somam 5,5 min; com o caminho e os nomes, perto de 10. A fatia vai de 20 para cerca de 30 min, em
pedaços de 2 a 5. Nada disso é obrigatório.

**Prêmios sobre a economia do `rpg.json` (cerca de 20 itens e 2.760 de experiência até o nível 8):** +4 itens com a
carvoaria, 1 lacaio de elite, +17 de calor máximo e 255 de experiência (9%). Quem fizer tudo chega às cidades mais forte: o Combate deve
medir Pedralva com e sem isso.

### Peso
| Quadro | Desenhos | Triângulos |
|---|---|---|
| Pior luta, do `gdd.md`: não muda; a vida ambiente já fugiu | 144 | 247 mil |
| Lugar: sai dos 45 e 45 mil do cenário | até 6 | até 6 mil |
| Passeio mais cheio, com animais: Venâncio 43 e 107,7 mil; 7 lacaios 14 e 36,4 mil; 6 animais grandes 12 e 15 mil; 24 miúdos 2 e 3,6 mil; 3 pessoas 6 e 15,6 mil; cenário 45 e 45 mil; interface 20 e 1 mil | **142** | **224 mil** |

- **Animal miúdo:** uma malha sem esqueleto, até 150 triângulos. A asa bate por conta da placa de vídeo, e o bando inteiro é 1 desenho.
- **Animal de luta** toma a vaga de um inimigo e é mais leve que um camponês.
- Chuva e nevoeiro: 1 desenho cada, dentro dos 20 de efeitos.

### Se apertar, corte nesta ordem
Tocha na serra, sino no nevoeiro, chuva, gente que avisa, moinho, pedreira. **Não corte:** covas, anta, carvoaria, ermida, nomes.

### Ordem de construção
1. Paisagens e chão. 2. Base comum de lugar (entrar, usar, prêmio, frio, zerar). 3. Covas e carvoaria. 4. Anta e ermida.
5. Nomes. 6. Arraial, pedreira, moinho. 7. Dia, tempo, gente e eventos.

**Pedido a quem cuida do `rpg.json`:** pôr em `salvar.campos`: `locais_feitos`, `nomes_lidos`, `hora_do_dia`.

## 7. Critérios (sim ou não)
1. Do mosteiro dá para chegar andando aos 7 lugares, e nenhum toca cidade, rio, estrada ou encontro.
2. Cada um dos 7 se completa sem que seja preciso matar todos os inimigos dele.
3. A anta não abre com 2 lacaios, abre com 3 e nunca prende o Venâncio dentro.
4. Na ermida nenhum lacaio entra, e o calor não desce de 1 só por estar lá.
5. Na carvoaria o calor passa do máximo, e sair do alcance do forno interrompe as próximas ondas.
6. No arraial, andar devagar até o baú e sair não acorda ninguém; correr acorda.
7. Tomar a cidade dona muda o chão e a regra do lugar.
8. Pessoa em rotina que chega à cidade deixa 2 defensores na entrada, sem aumentar o total.
9. Ler 4 nomes dá +3 de calor máximo, e isso continua depois de fechar e abrir.
10. Nevoeiro à noite não deixa inimigo ilegível, e ninguém acorda a menos de 6 m nem a mais de 12 m.

## 8. O que ficou diferente do desenho (as sete atividades, construídas)
- **Começo:** covas e carvoaria começam pelo botão. Pedreira e arraial começam ao entrar. Na ermida, o botão apaga a vela.
- **Covas:** com gente lutando, o relógio para e o passo errado não conta. Tocar a campainha de novo repete a ordem, sem devolver o tempo.
- **Carvoaria:** sair do pé do forno depois de 1 s fecha por 300 s. O calor que passou do máximo é a parte clara da barra e cai 0,5 por segundo.
- **Anta:** o que se mexe é uma pedra na entrada do corredor, não o chapéu. O botão "Deixar" põe o lacaio na laje; ele não sai para lutar.
- **Arraial:** só a ronda enxerga (o chão mostra até onde); os parados só ouvem. Correr lá dentro chama os lacaios junto.
- **Pedreira:** lacaio fora de luta sai de baixo da pedra sozinho; em luta, não.
- **Moinho:** quem vem no terceiro erro é um Cepo comum: não há modelo de moleiro. Vale a hora em que o golpe começa, não a do impacto.
- **Elites:** agora continuam no exército depois de fechar e abrir. Com as contas cheias, o prêmio das covas toma o lugar de um comum.
- **Sinal:** a câmera só vê uns 9 m, então o feixe de luz não basta. Até 48 m, um disco na beira da tela dá o nome e os metros, só com sossego e só até o prêmio sair uma vez.
- **Não feitos nesta leva:** pessoas em rotina, nomes, segredos, dia e tempo, animais (critérios 8, 9 e 10).
