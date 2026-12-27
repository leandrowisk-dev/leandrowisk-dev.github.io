# Árvore livre: o jogador monta a build

Decisão do Game designer, 26/12/2026. Obedece a três decisões do usuário: "quem vai montar é o jogador", "use a estrutura do Diablo 4" e o fim da guerra de cidades. Conferida com [`d4/mapa.md`](d4/mapa.md). Substitui `livro/arvore.md`, que só muda quando esta etapa for construída.

**Os números são conta,** feitos numa cópia do simulador. Nada disto foi jogado. O piloto confirma.

## Em dez linhas
1. **Sai a aba Builds** e o botão que escrevia uma pronta. Entram 3 lugares para guardar as builds do próprio jogador.
2. **Grupos que abrem por nível,** como no Diablo 4: Básica, Principal, Exército, Corpos, Frio e brasa, Suprema.
3. **Cada habilidade:** graus de 1 a 5, um ajuste entre dois, outro ajuste entre dois, e uma transformação entre três. São 12 combinações por habilidade; hoje são 3.
4. **O golpe da arma e o exército também se moldam.** Não gastam espaço na barra.
5. **As passivas saem da árvore.** Os efeitos que se sentiam viram ajustes.
6. **As especializações fazem de pedras-chave:** uma regra nova com um preço. Uma no nível 5, outra no 10. Não custam ponto.
7. **32 pontos no nível 30,** todos de nível. Uma build completa pediria 53: escolhe-se o que falta.
8. **Trocar é grátis** fora da luta, sempre.
9. **Quem está perdido** recebe 3 sugestões a cada nível, com o motivo escrito. Nunca uma build pronta.
10. **Dá para fazer já:** 8 habilidades de barra, o golpe, o exército e a Suprema. Nenhum modelo nem animação nova.

## Diablo 4, Path of Exile 2 e nós
| | Diablo 4 hoje | Path of Exile 2 | Nós |
|---|---|---|---|
| Forma | Seis grupos, abertos por nível | Um mapa enorme, igual para todas as classes | Seis grupos, abertos por nível |
| Dentro da habilidade | Três ramos: ajuste, ajuste, variante. Um de cada | De 2 a 5 encaixes de apoio | Igual ao Diablo 4: 2, 2 e 3 |
| Graus | Até 15, uns 10% cada | Nível da gema, até 20 | Até 5, uns 11% cada |
| Elemento | A variante pode trocar a categoria | Alguns apoios somam elemento | A transformação pode trocar |
| Passivas | Saíram da árvore em 2026 | Pequenas, uma forte no fim de cada grupo | Saem |
| Regra com preço | Livro dos Mortos, só do Necromante | Pedras-chave | Especializações |
| Pontos | Até 83 | Um por nível, mais missões | 32 |
| Desfazer | Grátis | Custa ouro | Grátis |

**Fontes.** Os ramos, a troca de categoria, os 83 pontos e a saída das passivas: [Blizzard, Lord of Hatred](https://news.blizzard.com/en-gb/article/24267729/prepare-for-the-reckoning-lord-of-hatred-draws-near). Níveis dos grupos, 15 graus, desfazer grátis e tudo o que é do Path of Exile 2 vieram das páginas do Maxroll recolhidas de manhã. Não as reabri: o site não quer ferramentas automáticas. Não achei esses números em página oficial.

**O que não copiei, e porquê:** 15 graus de 10% (com 32 pontos seriam só enchimento); mapa gigante e nós de caminho (não cabem no celular, e o usuário escolheu a estrutura do Diablo 4).

## A estrutura
```
            Grau 1 --- 2 --- 3 --- 4 --- 5      (+1 ou +2 vindos de peça)
 APRENDER ----+
              |---- AJUSTE 1:        ( ) ou ( )
              |---- AJUSTE 2:        ( ) ou ( )
              +---- TRANSFORMAÇÃO:   < > ou < > ou < >
```
1. **Aprender custa 1 ponto** e dá o grau 1. Golpe, Estilhaço e Os mortos se erguem já vêm aprendidos.
2. **Tudo custa 1 ponto:** cada grau, cada ajuste, a transformação.
3. **Cada escolha abre por nível,** e só pede a habilidade aprendida. Dá para ir direto à transformação sem comprar os ajustes.
4. **Uma escolha por ramo.** Tocar na outra troca, e o ponto acompanha.
5. **Nada pede outra coisa:** somem os "gaste antes 6 pontos" e os nós que pedem passiva.
6. **A barra** tem 3 espaços, 4 no nível 5. Mais o Ataque e a Suprema, nos botões deles.
7. **Nenhuma escolha anula outra da mesma habilidade.** Se a transformação troca o elemento, o ajuste diz o que faz no elemento novo.
8. **Quem manda no elemento:** a Essência da peça; depois a transformação; depois o de nascença. No golpe, a arma; depois a Mão Fria.

**Cantos**
| Se | Então |
|---|---|
| Troca-se uma escolha com uma vela ou lasca no ar | O que já saiu acaba como era |
| Tira-se o ponto de aprender | Voltam todos os pontos daquela habilidade, e ela sai da barra |
| A barra enche e aprende-se outra | A nova espera fora; a tela pergunta qual sai |
| Estalar sem corpo a até 12 m | Não sai, não gasta recarga, e o botão diz "Sem corpo" |
| Dois estouros e a Pira juntos | Teto de 4 estouros por segundo, já escrito no combate |
| Puxada em gente pesada ou elite | Metade da distância. Chefe não se mexe. Quem está sem arma também não |
| Dois ânimos, duas marcas, duas lentidões | Vale o maior, como hoje |

## Os níveis
**Nível máximo 30, para sempre.** Um ponto por nível a partir do 2, e **mais um nos níveis 4, 8 e 12**: 29 + 3 = **32**. Os três extras eram de expulsar cidades. Agora nada na árvore depende de cidade, nem o limite de lacaios.

| Nível | Pontos ao todo | O que abre |
|---|---|---|
| **1** | 0 | Golpe, **Estilhaço de osso**, Os mortos se erguem. 3 lacaios |
| **2** | 1 | **Grupo Exército:** Avançar, Cortejo. Ajuste 1 da Básica e da Principal |
| **3** | 2 | **Grupo Corpos:** Estalar, Cova antiga. Ajuste 2 da Principal, ajuste 1 do Exército |
| **4** | 4 | **Grupo Frio e brasa:** Sopro, Vela, Apagar. **Dois pontos.** Ajuste 2 da Básica, ajuste 1 dos Corpos. +1 lacaio |
| **5** | 5 | **Especialização. 4º espaço. Transformação do Estilhaço.** Ajuste 2 do Exército, ajuste 1 de Frio e brasa |
| **6** | 6 | **Suprema.** Ajuste 2 dos Corpos. +1 lacaio |
| **7** | 7 | **Transformações da Básica e do Exército.** Ajuste 2 de Frio e brasa |
| **8** | 9 | **Transformações dos Corpos. Dois pontos.** Ajuste 1 da Suprema. +1 lacaio |
| **9** | 10 | **Transformações de Frio e brasa** |
| **10** | 11 | **Segunda especialização.** Ajuste 2 da Suprema. +1 lacaio: 7, o limite |
| **11** | 12 | **Transformação da Suprema** |
| **12** | 14 | **Dois pontos** |
| 13 a 30 | 15 a 32 | 1 ponto. Nos níveis 14, 17, 20, 23 e 26, uma habilidade nova, quando existir. Joias como no livro |

**Porque 32.** Uma build completa são 53 pontos: golpe 7, exército 7, Estilhaço 7, outras três habilidades 8 cada, Suprema 8. No 12 tem-se 26% disso; no 30, 60%. Dá para ter tudo aprendido e duas coisas no máximo, ou quatro bem moldadas; nunca tudo.
**A escolha nasce cedo:** no nível 4 já se decide entre mais um botão e um botão melhor.

**A Suprema fica no nível 6.** O jogo novo sai do vale perto do 8: com ela no 8, quase ninguém a usaria nas fortalezas. E o jogo salvo de hoje já a tem no 6. No Diablo 4 ela abre no 19 de 70, que aqui daria 8; fica o 6 porque a nossa primeira aventura é mais curta.
**Saem duas regras do livro:** o "grau 4 no nível 25", porque os graus já vão a 5, e a "Emenda" do 15, porque tirava metade do preço da especialização, e o preço é a graça dela.

## As escolhas, habilidade por habilidade
**Código:** *pronto*, já existe igual; *ajustar*, existe com outro número; *da passiva*, o efeito existe na árvore de hoje; *novo*, por fazer.
Os números do Estalar, da Cova e do Estilhaço já são os do mapa novo: corpo em vez de lacaio, Puxada e linha que limpa.

#### Golpe da arma
**Básica, nível 1.** Sem botão a mais: é o Ataque. Sem mana. O número é o da arma. **Cada grau:** +8% de dano do golpe.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Enche mais mana | Cada golpe que acerta dá 20% mais mana | novo |
|  | Bate mais forte | O golpe fere 10% mais | novo |
| **Ajuste 2**, nível 4 | Bater protege | Acertar dá 6% menos dano recebido por 3 s | novo |
|  | Mais críticos | +4% de chance de crítico, em tudo o que é seu | novo |
| **Transformação**, nível 7 | **Abre a guarda** | O 4º acerto seguido na mesma pessoa a deixa Vulnerável por 3 s | novo |
|  | **Embala** | Cada queda faz os golpes saírem 6% mais depressa por 5 s, até 3 vezes | novo |
|  | **Aponta o alvo** | Os lacaios largam o que fazem e atacam quem você acertou, com 15% mais dano | novo |

#### Estilhaço de osso
**Principal, nível 1.** 25 de mana, sem recarga. Lasca reta de 7 m, atravessa **4** (hoje 2, com 1,8 a 2,6): 1,7 / 1,85 / 2 / 2,15 / 2,3 vezes o dano base, e Sangramento. **Cada grau:** +0,15, ou seja, uns 9%.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Vai e volta | Volta para a sua mão e fere outra vez, com 15% da força | ajustar |
|  | Mais larga | A lasca é uma vez e meia mais larga: pega também quem está encostado à linha | novo |
| **Ajuste 2**, nível 3 | Custa menos | Custa 22 de mana, e não 25 | novo |
|  | Marca mais fundo | O Sangramento tira 60% mais. De gelo: a Lentidão dura 1,5 s a mais | novo |
| **Transformação**, nível 5 | **Três em leque** | Três lascas num leque de 40°, cada uma com 46% do dano; cada uma atravessa 3 | ajustar |
|  | **Fica cravada** | Fica na pessoa por 6 s; o próximo Estalar, ou crítico, tira mais 30% | ajustar |
|  | **Vira gelo** | Passa a ser de frio: Lentidão no 1º acerto, Congelamento no 2º. Já não sangra | novo |

#### Os mortos se erguem
**Exército, nível 1.** Sozinha: não gasta espaço nem mana. Um corpo a até 6 m se ergue a cada 3 s, enquanto houver lugar. **Cada grau:** +6% de dano e +5% de vida dos lacaios.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Pega dois | O golpe do lacaio pega também o vizinho, com 30% do dano | da passiva |
|  | Protegidos por você | Lacaio a até 4 m de você leva 20% menos dano | da passiva |
| **Ajuste 2**, nível 5 | Mortos dão mana | Cada queda feita por lacaio dá 4 de mana | da passiva |
|  | Levantam outra vez | A cada 10 s, o lacaio que cai volta em 2 s com 40% da vida | da passiva |
| **Transformação**, nível 7 | **Mortos de gelo** | O golpe dos lacaios é de frio, sem perder dano: Lentidão. Não congela | novo |
|  | **Mortos em brasa** | O golpe dos lacaios é de fogo: Queimadura, com metade da força | novo |
|  | **Mortos apressados** | Batem 25% mais depressa e têm 20% menos vida | novo |

#### Toque de avançar
**Exército, nível 2.** 15 de mana, 12 s. O exército corre ao ponto mirado: +112 / 129 / 146 / 163 / 180% de dano. **Cada grau:** +0,5 s, de 4 a 6 s, e o dano ao lado.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Dura mais | A ordem dura 1 s a mais | novo |
|  | Chegam inteiros | Sob a ordem, os lacaios levam 30% menos dano | novo |
| **Ajuste 2**, nível 5 | Marca o alvo | Quem está no ponto mirado leva 20% mais dos lacaios durante a ordem | novo |
|  | Quedas dão mana | Cada queda durante a ordem dá 8 de mana | novo |
| **Transformação**, nível 7 | **Chamam a atenção** | Quem está a 4 m do ponto só ataca lacaio por 3 s; o bônus de dano cai 30% | ajustar |
|  | **Primeiro golpe pesado** | O 1º golpe de cada lacaio vale 2,5 vezes e faz tropeçar; a ordem dura 40% menos | ajustar |
|  | **Fazem uma roda** | Voltam e cercam você por 3 s, com metade do dano recebido; quem entra fica lento. O bônus de dano cai 30% | ajustar |

#### Cortejo
**Exército, nível 2.** 50 de mana, 30 s. Ergue todo corpo a até 7 m; os que passam do limite duram 12 / 14 / 16 / 18 / 20 s. **Cada grau:** +2 s, e +10% de vida de quem se ergue.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Chama de mais longe | Ergue corpos a até 10 m, e não 7 | novo |
|  | Custa menos | Custa 35 de mana, e não 50 | novo |
| **Ajuste 2**, nível 5 | Os a mais ficam | Os que passam do limite duram 6 s a mais | novo |
|  | Erguer dá escudo | Cada corpo erguido dá a você um escudo de 4% da vida por 8 s, até 16% | novo |
| **Transformação**, nível 7 | **Volta depressa** | Recarga de 16,5 s, e não 30, mas ergue no máximo 2 | pronto |
|  | **Grito de guerra** | Todo o exército bate 30% mais por 8 s | ajustar |
|  | **Vão-se com estrondo** | Os que passam do limite correm e estouram no fim do tempo | pronto |

#### Estalar ossos
**Corpos, nível 3.** **0 de mana, 1,5 s, gasta 1 corpo** (hoje: 1 lacaio, 20 de mana, 10 s). O corpo mais perto do alvo estoura: 16 / 18 / 20 / 22 / 24 em 3 m, e quem é pequeno tropeça. **Cada grau:** +11% de dano, e +15 cm de raio.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 4 | Alcança mais longe | O estouro é 25% mais largo | ajustar |
|  | Mais forte no centro | Quem está mais perto do estouro leva 35% mais | ajustar |
| **Ajuste 2**, nível 6 | Estoura e se ergue | Uma vez a cada 10 s, o corpo que estoura também se ergue como lacaio, se houver lugar | novo |
|  | Grupo dá mana | Pegar 3 ou mais dá 5 de mana | novo |
| **Transformação**, nível 8 | **Atordoa** | 25% menos dano, e Atordoamento por 1,5 s | ajustar |
|  | **Estoura duas vezes** | Dois estouros de 57% do dano, com 0,6 s entre eles | novo |
|  | **Vira fogo** | Passa a ser de fogo: 10% mais dano, e deixa todos com Queimadura | novo |

#### Cova antiga
**Corpos, nível 3.** 10 de mana, 12 s. **A Puxada.** Abre uma cova a até 6 m: arrasta para ela quem está a 3,5 m, e deixa um corpo. **Cada grau:** +25 cm de puxada, e +10% de vida e dano de quem se ergue dela.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 4 | O corpo rende mais | Se virar mana, o corpo dá 14, e não 4 | novo |
|  | Terra mole | Quem foi puxado fica lento por 3 s | novo |
| **Ajuste 2**, nível 6 | Num instante | O gesto leva metade do tempo, e a recarga é 1,5 s menor | novo |
|  | Puxa de mais longe | Puxa de 5 m, e não de 3,5 | novo |
| **Transformação**, nível 8 | **Dois corpos** | Deixa dois corpos; a recarga sobe 30% | ajustar |
|  | **Levanta sozinho** | O corpo se ergue em 2 s com a vida cheia, se houver lugar no exército | ajustar |
|  | **Caem dentro** | Quem foi puxado cai dentro: Atordoamento por 1,5 s | ajustar |

#### Sopro frio
**Frio e brasa, nível 4.** 30 de mana, 10 s. Cone de 5 m: 22 / 26 / 30 / 34 / 38 de frio, e Lentidão de 30 a 50% por 3 s. **Cada grau:** +4 de dano e +5% de Lentidão.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Chega mais longe | O sopro chega 2 m mais longe | novo |
|  | Mais forte de perto | Quem está a até 2,5 m leva 30% mais | novo |
| **Ajuste 2**, nível 7 | O efeito fica mais | Lentidão dura 2 s a mais; o gelo, 0,4 s; a Queimadura tira 40% mais | novo |
|  | Corpos dão mana | Cada corpo no cone se desfaz e dá 4 de mana | pronto |
| **Transformação**, nível 9 | **Congela na hora** | Congelamento por 1,2 s em vez de Lentidão | pronto |
|  | **Vira uma faixa** | Faixa reta 3 m mais comprida, com 30% mais dano | pronto |
|  | **Vira fogo** | Passa a ser de fogo: 20% mais dano e Queimadura. Já não atrasa | novo |

#### Vela posta
**Frio e brasa, nível 4.** 35 de mana, 10 s. Crava uma vela: 7 / 8 / 9 / 10 / 11 de fogo por segundo em alguém a até 6 m, e Queimadura. Duas no máximo. **Cada grau:** +1 de dano e +1 s, de 8 a 12 s.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Atira mais longe | Atira a até 9 m, e não 6 | novo |
|  | Queima ao cravar | Ao cravar, meia chama em todos a até 2,5 m | novo |
| **Ajuste 2**, nível 7 | Tomba no fim | Quando acaba, tomba: 12 de dano a até 3 m, e o efeito dela | ajustar |
|  | Luz que protege | A até 4 m de uma Vela, você leva 8% menos dano | novo |
| **Transformação**, nível 9 | **Atira em dobro** | Atira o dobro das vezes e dura 40% menos | ajustar |
|  | **Anda com o exército** | Vai nas costas do lacaio mais forte e persegue o alvo com ele | ajustar |
|  | **Vira chama fria** | Passa a ser de frio, com 10% mais dano: Lentidão, e Congelamento em quem já está lento | novo |

#### Apagar
**Frio e brasa, nível 4.** 0 de mana, 8 s. Apaga quem arde a até 9 m: cada um leva o que faltava, vezes 1 / 1,1 / 1,2 / 1,3 / 1,4, mais 8 / 10 / 13 / 15 / 18, e devolve 8 de mana, até 30. **Cada grau:** Os números ao lado.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Mais gente, mais dano | 8% mais dano por pessoa apagada, até 40% | novo |
|  | Forte num só | Se só um arde, fere 50% mais | novo |
| **Ajuste 2**, nível 7 | Devolve mais mana | 13 de mana por pessoa, até 50, e não 8 até 30 | novo |
|  | Fumo nos olhos | Quem se apaga tropeça e fica lento por 2 s | novo |
| **Transformação**, nível 9 | **Passa o lume** | Cada um que se apaga acende um vizinho a até 2,5 m com a força toda | ajustar |
|  | **Guarda a força** | Metade da mana, mas cada um dá a você 2,5% de dano por 6 s, até 5 vezes | ajustar |
|  | **Cobra as feridas** | Vale também para o Sangramento: tira de uma vez o que faltava | novo |

#### Ofício de trevas
**Ultimate, nível 6.** 60 s, nada a encurta. Sete velas andam com ele e apagam-se uma por segundo: 14 de fogo a 3,5 m. A última: 50 a 6 m, e Atordoamento. **Cada grau:** +8% de dano.

| Quando | Escolha uma | O que faz | Código |
|---|---|---|---|
| **Ajuste 1**, nível 8 | Velas mais largas | Cada vela fere a até 5 m, e não 3,5 | novo |
|  | A contagem protege | Enquanto há velas acesas, você leva 20% menos dano | novo |
| **Ajuste 2**, nível 10 | Velas dão mana | Cada vela que se apaga dá 6 de mana | novo |
|  | Último estrondo maior | A última vela fere 50% mais | novo |
| **Transformação**, nível 11 | **Dez velas** | Dez velas, e não sete; a última fere 30% menos | pronto |
|  | **Cresce com as quedas** | Cada pessoa que cai na contagem soma 12% ao último estrondo, até 72% | pronto |
|  | **Somem com você** | Enquanto há velas acesas, quem está longe não o vê | pronto |

**Corpos:** 15 no chão; o mais velho some. Um grupo derrubado dá uma corrente de estouros. Se o celular não aguentar, vira monte de ossos com brilho, como diz `d4/1-luta.md`.
**Poderes lendários a acertar com isto:** *Osso que volta* fala do lacaio estalado, que já não há: passa a "o corpo estalado se ergue 5 a 3 s depois". *Cova funda* e *Geada que passa* ficam. *Estouro em cadeia* fica, a vigiar.

## As especializações: as nossas pedras-chave
São o lugar da ideia do Path of Exile 2: **mudam uma regra e cobram por isso.** Até duas, uma de cada família. Grátis, porque o preço está escrito nelas. Jogar sem nenhuma é válido.

| Família | Especialização | Regra nova | Preço | Desde |
|---|---|---|---|---|
| **Exército** | **Procissão** | O exército se ergue a cada 1 s, e não 3. Lacaios batem 20% mais, e cada queda feita por eles dá 5 de mana | O seu golpe fere 20% menos e enche 25% menos mana | já |
| | **Abade** | Só 3 lacaios, enormes, que batem em três | Cada um que cai é um terço da força | depois |
| | **Silêncio** | Os lacaios ficam no livro, e cada nome guardado dá força a você | Ninguém o protege | depois |
| **Corpo** | **Pira** | Tudo o que gasta um corpo gasta dois; o segundo rende 30% | O exército para de se erguer com 4 de pé, e bate 15% menos | já |
| | **Cova Rasa** | Corpo no chão dá Veneno a quem está perto | O exército se ergue devagar | depois |
| **Mão** | **Mão Fria** | O golpe sai de longe, é de frio e atravessa três, com 80% do dano | Enche 25% menos mana | já |

- **Mudei os números.** Com os de hoje, cada uma tirava de 4 a 15% do dano de uma build comum, e duas juntas até 28%: seriam armadilha. Com estes, ficam entre 91 e 104% de quem não usa nenhuma, sozinhas ou aos pares.
- **Preço igual não se soma duas vezes:** a mana do golpe nunca cai abaixo da metade.
- **Duas da mesma família não se juntam,** porque dizem o contrário uma da outra.
- **Já são 7 jeitos:** nenhuma, três sozinhas, três pares. Com as seis, 18.
- **A Pira pede Estalar** na barra. A tela avisa antes: "Sem Estalar, não faz nada".

## As passivas saem
**Recomendo tirar todas.** O Diablo 4 fez o mesmo, e cá há mais três razões: são 32 no livro, quase todas "+ um pouco por cento", que não se sentem; disputam pontos com o que muda o jogo; e enchem a tela do celular.
| O que davam | Para onde foi |
|---|---|
| Roçadoura larga, Passo junto, Paga dos mortos, Ossos teimosos | Ajustes de *Os mortos se erguem* |
| Fio novo, Ossos fortes | Graus de *Os mortos se erguem* |
| Mão pesada, Olho certo, Pano grosso | Graus e ajustes do Golpe |
| Cinza fina, Lasca fina, Lume que dura, Gelo grosso | Graus, e os ajustes "marca mais fundo" e "o efeito fica mais" |
| Osso limpo, Cova que paga | Ajuste da Cova |
| Passo leve, Mão aberta, Osso duro, Mão certa | Já são linhas de peça |
| Brasa guardada, Último alento, Frio na mão, Mão no lume, Vigília longa, Livro cheio | Ficam para poderes lendários e páginas de mestre |

**O que se perde:** vida e defesa vindas da árvore. A conta diz que o dano fica igual ao de hoje no mesmo nível. A defesa é a primeira coisa a medir; se faltar, sobe a vida por nível, de 6 para 7.

## Peças com "+1 grau"
- A linha diz **"+1 grau em Estalar ossos".** Sai em cabeça, braços, pernas e pés, Raro ou melhor, no máximo uma por peça. Serve qualquer habilidade de barra, o Golpe e Os mortos se erguem. A Suprema, não.
- **Até +2 por habilidade.** Compra-se até o grau 5; a peça leva até o 7. Cada grau vale o mesmo passo dos outros.
- **Entra na base do golpe,** onde o grau já entra: não é um multiplicador novo.
- **Habilidade não aprendida:** a peça abre-a no grau 1, se o nível dela já abriu. Escolhas só depois de a aprender com ponto.
- **Tirar a peça** tira o grau; nenhum ponto se perde. Na tela, o grau da peça é uma conta de outra forma e diz de onde vem.
- **Metade destas linhas** sai para o que está na barra, a regra que os poderes já usam.
- **Conta:** com quatro destas linhas, o meio ganha de 6 a 9% de dano. A pior combinação sobe a **155%**, acima do teto: é Avançar no grau 7. **Correção:** Avançar aceita só +1. Com isso, a pior passa a 147% e as outras ficam até 142%. A conta não descontou a linha que a peça deixa de ter, por isso exagera um pouco. Por isso é o último passo da lista

## Quem não sabe por onde começar
1. **Ao subir de nível,** depois da luta, um aviso pequeno: "1 ponto". Tocar abre **3 cartas:** uma melhora o que ele mais usa, uma combina com o que já tem, uma é um botão novo ou uma defesa. Cada carta diz o motivo: "Combina: o seu Sopro congela, e isto parte o gelo". Pode fechar e guardar o ponto.
2. **Nome que diz o efeito.** A habilidade tem sabor, "Estalar ossos"; o ajuste diz "Alcança mais longe".
3. **Etiquetas:** um alvo, grupo, junta, defesa, mana, exército, frio, fogo. Sempre palavra com ícone.
4. **Elo verde: "combina".** Acende quando a escolha põe um estado que ele aproveita, aproveita um que ele põe, ou serve um poder ou peça vestida. É a tabela de sinergia que já existe, lida pela máquina.
5. **Seis luzes da barra:** enche, limpa grupo, junta, defende, comanda, decide. Apagada quer dizer "ninguém faz isto". Avisa, não proíbe. É a ideia de `d4/1-luta.md`: toda build precisa de uma que limpe grupo.
6. **Provar sem ponto:** qualquer escolha já aberta pelo nível, uma de cada vez, até acabar a luta seguinte. Cada uma prova-se uma vez por nível.
7. **Errar não custa.** Está escrito no alto da tela: "Trocar é grátis".

## As telas, 1280 × 720, letra de 20 ou mais
O estilo é do Designer de interface; aqui está só a organização. É a do Diablo 4, com um grupo de cada vez, porque a árvore inteira não se lê num celular.

**1. Árvore, uma aba do Livro**
```
+--------------+------------------------------------------+----------------------+
| Básica       | [Estalar] [Cova antiga]      PONTOS: 3   | VIRA FOGO            |
| Principal    |------------------------------------------| Passa a ser de fogo: |
| Exército     | ESTALAR OSSOS   grau 3  o o o . .  [+]   | 10% mais dano, e     |
|>CORPOS     1 |------------------------------------------| deixa todos com      |
| Frio e brasa | [Alcança mais longe] [Forte no centro ]  | Queimadura           |
| Suprema      |    grupo                um alvo          |                      |
|--------------| [Estoura e se ergue] [Grupo dá mana   ]  | Agora:  22 de dano   |
| Especializ.  |    exército             mana             | Depois: 24, e arde   |
|              |                                          |                      |
|              | <Atordoa> <Estoura duas vezes> <Vira     | (elo) Combina: o seu |
|              |  defesa     um alvo, grupo       fogo>   | Apagar cobra o fogo  |
|              |------------------------------------------|                      |
| Minhas       | (1)(2)(3)(4) (SUPREMA) (espec.)(espec.)  | [ Provar ]           |
| builds       | enche limpa junta defende comanda decide | [ Usar 1 ponto ]     |
+--------------+------------------------------------------+----------------------+
```
| Parte | Lugar e medida |
|---|---|
| Grupos, à esquerda | 176 de largura, 8 botões de 80 de altura. Um número mostra quantas escolhas dá para comprar ali |
| Habilidades do grupo | Até 7 ícones de 88, no alto do meio |
| Nome, graus e [+] | Faixa de 60; o [+] tem 88 de largura |
| Ajustes | Duas linhas de dois cartões de 347 × 100 |
| Transformações | Três cartões de 227 × 140, em losango no canto, como no Diablo 4 |
| Barra | 4 espaços de 88, Suprema de 100, duas especializações de 72; por baixo, as seis luzes |
| Painel, à direita | 342 de largura; texto de 22; dois botões de 80 de altura, sempre no mesmo lugar |

Tocar mostra; o botão compra. **Comprada:** cheia. **Pode:** contorno claro. **Fechada:** apagada, com "nível 8". O que ainda não existe no jogo não aparece.

**2. Subiu de nível** (por cima do jogo parado, só fora da luta)
```
+----------------------------------------------------------------------+
|                 NÍVEL 7          1 ponto para usar                    |
| +------------------+  +------------------+  +------------------+     |
| | ESTILHAÇO        |  | ESTALAR          |  | GOLPE            |     |
| | Custa menos      |  | Mais longe       |  | Bater protege    |     |
| | 22 de mana, não  |  | O estouro é 25%  |  | 6% menos dano    |     |
| | 25               |  | mais largo       |  | por 3 s          |     |
| | É a que mais usa |  | Combina com Cova |  | Você não tem     |     |
| |                  |  |                  |  | nenhuma defesa   |     |
| +------------------+  +------------------+  +------------------+     |
|      [ Usar neste ]         [ Ver a árvore ]        [ Depois ]       |
+----------------------------------------------------------------------+
```

**3. Minhas builds**
```
+----------------------------------------------------------------------+
| (1) GELO E OSSO         em uso    | (2) FILA DE BRASA                 |
|  ícones da barra, 2 espec., arma  |  ícones da barra, 2 espec., arma  |
|  [Guardar por cima] [Mudar nome]  |  [ Usar ]   Falta: Duas Penas     |
|-----------------------------------+-----------------------------------|
| (3) vazia   [ Guardar a de agora ]        Trocar é grátis             |
+----------------------------------------------------------------------+
```
- **Guarda** a árvore, a barra, as especializações e as peças vestidas. **3 lugares,** como pede `d4/2-itens-e-poder.md`.
- **O nome** vem sugerido pelo que ele escolheu e pode ser escrito à mão.
- **Usar** só fora da luta. Vai buscar as peças à bolsa e ao baú, e as que saem ocupam o lugar delas. Peça vendida ou desmanchada: troca o resto e diz o que falta.
- **Peça guardada numa build** avisa antes de ser vendida ou desmanchada.
- **Mais pontos do que quando guardou:** os que sobram ficam soltos. **Escolha que mudou numa versão nova:** o ponto volta solto.

**4. Na luta** nada muda de lugar. O botão da habilidade ganha a cor do elemento quando a transformação o troca, e o Estalar mostra quantos corpos há perto.

## Três jogadores, três builds
Exemplos tirados do sorteio, no nível 12 com 14 pontos. **Só provam variedade; não vão para o jogo.** 100% é o meio.

| | **Quem manda** | **Quem queima e estoura** | **Quem aguenta no meio** |
|---|---|---|---|
| **Joga assim** | Fica atrás, dá a ordem e deixa os mortos trabalhar | Acende, apaga e estoura o que cai, sem parar | Junta todos na cova e luta dentro da roda dos seus |
| **Golpe** | Grau 2, *Bate mais forte* | Grau 1 | Grau 1, *Bater protege* |
| **Os mortos se erguem** | Grau 2 | Grau 1 | Grau 2 |
| **Barra** | Avançar **5**, *Dura mais*; Estalar, *Forte no centro*; Estilhaço, *Fica cravada*; Apagar | Estilhaço **3**, *Vai e volta*, *Custa menos*, **Vira gelo**; Estalar 2, **Vira fogo**; Apagar 2, *Devolve mais mana*; Avançar | Cova, **Caem dentro**; Avançar, **Fazem uma roda**; Apagar, **Passa o lume**; Estilhaço, *Mais larga*, *Custa menos*, **Vira gelo** |
| **Suprema** | Grau 1 | Grau 2 | Grau 1, *A contagem protege*, **Somem com você** |
| **Especializações** | Mão Fria e Procissão | Procissão e Pira | Mão Fria e Procissão |
| **Arma** | Lanterna dos Mortos, de fogo | Báculo do Abade, de fogo | Pá de Coveiro, de fogo |
| **Dano num só / em cinco / aguenta** | **124** / 98 / 99% | 87 / **125** / 106% | 95 / 99 / **198%** |

O sorteio fez as escolhas; nenhum deles foi desenhado por mim.

## Equilíbrio: como se mede sem builds prontas
**O problema:** seis builds conhecidas não dizem nada sobre as milhares que os jogadores vão montar. Só escolher 4 das 8 habilidades e as especializações já dá 490 pontos de partida. Então a máquina monta por eles.

| Medida | Como | Meta |
|---|---|---|
| **Meio** | 24 ou mais barras e especializações **ao acaso**; o resto ajustado com atenção | É o 100% |
| **Descuido** | 40 ou mais árvores **todas ao acaso,** só com peças razoáveis | A de um em cada dez não cai abaixo de 70% |
| **Pior combinação** | Busca automática livre: troca tudo e sobe. Procura dano num só, em cinco, aguentar, e os dois juntos | Até **150%** do meio que procura o mesmo |
| **Troca de uma peça só** | As mesmas árvores, mudando uma escolha; mede num só, em cinco e aguentar | Cada escolha ganha pelo menos 1% em alguma coisa; nenhuma passa de 9% |
| **Obrigatória** | Quantas vezes aparece nas dez melhores de cada busca | Nenhuma em mais de 80% |
| **No jogo** | O piloto joga 12 árvores sorteadas, além das seis antigas, que ficam só como régua | Mortes e tempo dentro da faixa de hoje |

### O que a conta deu
| Pior combinação, contra o meio | Nível 5 | Nível 10 | Nível 12 |
|---|---|---|---|
| Dano num só | 131% | **147%** | 142% |
| Dano em cinco | 141% | **149%** | 139% |
| Aguentar | 129% | 127% | 128% |
| Os dois juntos | 125% | 121% | 119% |

| O resto | Nível 5 | Nível 10 | Nível 12 |
|---|---|---|---|
| Oito em cada dez, com atenção | 83 a 109% | 82 a 111% | 88 a 110% |
| Tudo ao acaso: a do meio | 93% | 89% | 85% |
| Tudo ao acaso: uma em cada dez fica abaixo de | 79% | 76% | 75% |
| A pior que apareceu ao acaso | 71% | 61% | 69% |
| Dano do meio, num só / em cinco, por segundo | 46 / 92 | 90 / 170 | 120 / 216 |
| O mesmo na árvore de hoje, com as seis builds | 44 / 80 | 81 / 139 | 100 / 173 |

**Cabe no teto, mas sem folga:** 149% em cinco. O exército e o golpe ficam perto de hoje; o ganho em grupo vem do corpo sem mana e do Estilhaço que atravessa 4.

**O que quebrou e já corrigi nestas tabelas.** A primeira conta dava até 167% em cinco: quatro habilidades de ferir, Estilhaço em cima, Estalar de graça e Tenebrário ou fogo.
| Peça | Era | Fica |
|---|---|---|
| Estilhaço | 1,8 a 2,6 vezes | **1,7 a 2,3**, agora que atravessa 4 |
| Estalar | 18 a 26 na primeira conta com corpo | **16 a 24**: ainda derruba uma Vizinha, que tem 15 de vida |
| Fica cravada | +45% | **+30%**, porque o Estalar agora sai a toda hora |
| Quatro habilidades de ferir na barra | Recarga 80% maior | O mesmo, **e a Principal custa 25% mais mana**. Entra na regra 14 do combate |
| Tenebrário de Finados | Linha da arma: +12% de dano das habilidades | **+7%** |

**Por acertar no passo 2:**
- **Escolhas fracas,** menos de 1% em tudo: *Mortos em brasa* (subir a força da Queimadura de metade para inteira), *Marca o alvo* (de 20 para 30%), *Custa menos* do Cortejo (de 35 para 30 de mana), *Corpos dão mana* do Sopro (de 4 para 6), *Devolve mais mana* do Apagar (de 13 para 16) e *O corpo rende mais* (de 14 para 18). Ainda não refiz a conta com estes valores.
- **Escolhas à sombra da irmã:** *Aponta o alvo* perde de *Abre a guarda* em dano (de 15 para 25%); *Grito de guerra* perde de *Volta depressa* (de 30 para 40%). Também por conferir.
- **A mais forte:** *Vira gelo* no Estilhaço, +8,7% em cinco. Fica, mas vigiada.
- **O Estilhaço está em 94% das piores combinações.** Passa da meta de 80% porque é hoje a única Principal. Só se resolve com a segunda, a Corrente do livro: é a primeira habilidade nova a fazer.
- **Defender sai barato:** no exemplo acima, quem aguenta 198% quase não perde dano. Se o piloto confirmar, corta-se a defesa das peças ou o *Bater protege*.

**O que a conta não vê:** hordas de 14 a 40, distância, esquiva, quem resiste a cada elemento, e quantos corpos sobram de verdade. Mede cinco inimigos. Tem de ser refeita com os grupos da etapa 2.

### Regras para não quebrar
1. Quem escolhe entra na **base** ou na soma "como se joga" que já existem. Nenhum multiplicador novo.
2. Mana devolvida por escolhas: o teto de 5 por segundo vale para a soma de todas.
3. Quem trava não para a mesma pessoa duas vezes em 6 s. O enxame pode perder esta espera, como pede `d4/1-luta.md`; elites e pesados, não.
4. **Estalar não alimenta o próprio Estalar:** quem ele derruba deixa corpo, mas a recarga de 1,5 s e o teto de estouros seguram a corrente.
5. Passou de 150%: corrige-se a escolha, com o nome dela. Nunca a vida dos inimigos.
6. Uma escolha que perde em tudo é trocada por outra ideia, e não só por um número maior.

## Serve às seis classes
O esqueleto é de todas: grupos, níveis, 5 graus, 2 + 2 + 3, duas especializações, 32 pontos. Cada classe muda o conteúdo e o nome dos grupos do meio, com as escolas que já tem no livro. "A definir" é o golpe que limpa grupo, que o livro dela ainda não separa dos outros.
| Classe | Básica | Principal | Grupos próprios | O que se molda sem ocupar espaço |
|---|---|---|---|---|
| Necromante | Arma | Osso | Exército, Corpos, Frio e brasa | Os mortos |
| Cavaleiro da Morte | Arma | Ferro | Formação, Tambor, Soldo | Os quatro soldados |
| Bruxa das Águas | Arma | A definir | Cheia, Vazante, Barca | Os afogados |
| Bruxa do Fogo | Arma | A definir | Zimbro, Vento, Lume | Os mortos do fumo |
| Clérigo Sombrio | Arma | A definir | Rol, Tulha | Quem cai assentado |
| Caçador Sombrio | Arma | Tiro | Sombra, Trilho, Armadilha | Os perdidos |

**As outras 16 habilidades do Necromante** entram nestes grupos, uma a uma, cada uma com o seu 2 + 2 + 3: Corrente do livro na Principal; Mandador e Ceifa no Exército; Vala, Bolor, De cova a cova, Costelas e Mó nos Corpos; Drenar, Chão de vidro, Pegada fria e Rasto de cera em Frio e brasa. Mortalha, Alcunha, Calar e Cinza nos olhos formam um grupo novo, **Maldições,** quando a primeira ficar pronta. As três variações que cada uma já tem viram transformações.

## Jogo salvo antigo
1. **Todos os pontos voltam soltos,** contados pelo nível: 32 no 30, 14 no 12. Quem tinha pontos de expulsar cidades nunca fica com menos do que tinha.
2. **Ninguém acorda com a barra vazia:** as habilidades que estavam nela, e a Suprema se já a tinha, voltam aprendidas, 1 ponto cada. O resto fica na mão.
3. A especialização escolhida volta escolhida. Nível, peças, Livro e ouro não se tocam.
4. Quem já tinha mais lacaios do que o nível novo daria fica com os que tinha.
5. A tela abre uma vez e diz: "A árvore mudou. Os seus pontos voltaram. Trocar é grátis."
6. O arquivo de antes fica guardado, como em toda migração.

## Lista para o Programador
Um passo por vez; o jogo joga-se no fim de cada um. **Antes:** etapa 1 do mapa pronta (Estalar por corpo, Puxada, Estilhaço que atravessa 4, fim da guerra).

| # | Passo | Muda | Pronto quando |
|---|---|---|---|
| **1** | **Dados e livro** | `livro/dados/necromante/arvore.json`: saem passivas, `pede`, `gastos` e Emenda; entram `grupos`, os níveis dos ramos e os pontos extras. `habilidades.json`: 5 números em `por_grau`, e `letras` vira `escolhas`, com `ramo` 1, 2 ou 3. `livro/arvore.md` reescrito a partir daqui; `lendarios-e-ultimate.md`, `combate.md` 14 e 20 a 24, `armas.md` e `sinergia.md` alinhados, com `combate.json` e `armas.json`. `tabelas.py` e `conferir.py` | `conferir.py` sem erro, e acusa habilidade sem 2 + 2 + 3 |
| **2** | **Simulador livre** | `livro/simular.py`: sorteio, busca, troca de uma peça, sem depender de `builds.json`, que passa a chamar-se régua | As seis medidas saem num comando; nada acima de 150% |
| **3** | **Motor** | `testes/copiar_do_livro.py`, `projeto/dados/arvore.json`, `jogo/arvore.gd`, `jogo/heroi.gd`: grupos, 5 graus, pontos por nível, uma escolha por ramo, limite de lacaios por nível. As variações de hoje entram como transformações | Os testes da árvore passam com as regras novas; joga-se com a tela de hoje |
| **4** | **Ajustes de número** | `dados/classes/necromante.json`, `heroi.gd`, `luta.gd`: todos os que só mudam alcance, custo, dano, duração | Cada ajuste tem um teste: com ele muda, sem ele não |
| **5** | **Golpe e exército** | `luta.gd`, `lacaio.gd`: os 14 de Golpe e Os mortos se erguem | Idem, e nada pesa na foto de peso |
| **6** | **Transformações** | `estilhaco.gd`, `vela_posta.gd`, `trevas.gd`, `estados.gd`, `luta.gd`: elemento trocado, dois estouros, cobrar feridas, chama fria | As 33 transformações vistas em foto; o elemento lê-se sem cor |
| **7** | **Especializações** | `heroi.gd`, `luta.gd`: até duas, de famílias diferentes; números novos | Os três pares jogam-se; duas do Exército não entram juntas |
| **8** | **Jogo salvo** | `jogo/guardar.gd`: versão seguinte e migração | Todos os arquivos salvos dos testes abrem; nenhum perde ponto |
| **9** | **Tela da árvore** | `interface/tela_da_arvore.gd`, `no_da_arvore.gd`, `textos_da_arvore.gd`, com o estilo do Designer. Sai a aba Builds | Comprar qualquer escolha em 3 toques; nada sai da tela em 1280 × 720 nem em telas compridas |
| **10** | **Sugestões e provar** | `interface/escolha.gd` reaproveitada para as 3 cartas; `conselhos.gd`; `sinergia` nos dados | Em 200 árvores sorteadas, nenhuma carta sugere algo que não funciona |
| **11** | **Minhas builds** | Tela nova; `itens.gd`: número próprio em cada peça; `guardar.gd`. Para o nome no celular, a caixa de texto do próprio navegador | Guardar, trocar tudo, voltar: iguais. Vender uma peça e usar: diz o que falta |
| **12** | **Linha "+1 grau"** | `livro/dados/comum/jogo/pecas.json`, `itens.gd`, `texto_da_peca.gd` | Vestir muda o grau na tela; tirar devolve; nunca passa de +2 |
| **13** | **Medir** | `testes/piloto.gd`: compra ao acaso com semente; `medir_jornada.gd` | 12 árvores sorteadas acabam a jornada; tabela entregue ao Game designer |

**Entregas:** passos 1 a 5 e 8; depois 6 e 7; depois 9 a 11; por fim 12 e 13. Se faltar tempo, corta-se o provar e a linha "+1 grau". Não se corta: as transformações, as sugestões e as minhas builds.

**Como fica um dado**
```json
"estouro_de_brasa": {"nome": "Vira fogo", "ramo": 3, "etiquetas": ["fogo", "grupo"],
  "texto": "Passa a ser de fogo: 10% mais dano, e deixa todos com Queimadura",
  "muda": {"elemento": "fogo", "dano_vezes": 1.1}, "produz": ["queimadura"]}
```

**Para a arte, só por código:** lasca branca e fria; estouro em laranja; chama azulada da vela; faísca ou geada na arma dos lacaios; riscos de pó que correm para a cova. Forma primeiro, cor depois. Nenhum círculo cheio no chão: isso é só aviso de inimigo.

## Está pronto quando (sim ou não)
1. Um jogador novo compra a primeira escolha sem ajuda e sem abrir a árvore, pelas 3 cartas.
2. Cada habilidade aceita uma escolha de cada ramo, e trocar devolve o ponto.
3. O jogo não mostra nenhuma build pronta.
4. Uma build guardada volta igual, com barra, árvore e peças.
5. Um jogo salvo antigo abre com todos os pontos e com a mesma barra.
6. Nenhum ponto, lacaio ou nível de habilidade depende de cidade.
7. Com a mesma arma, *Vira gelo* e *Três em leque* distinguem-se numa foto sem cor.
8. A pior combinação achada fica até 150%, e nenhuma escolha está em mais de 80% das melhores.
9. Todo texto da árvore tem 20 pontos ou mais em 1280 × 720.

## Custos e riscos
**Custo:** é a maior mudança desde a árvore de hoje: 77 escolhas, das quais 8 prontas, 18 por ajustar, 4 vindas das passivas e 47 novas, quase todas de número. Nenhum modelo, animação ou personagem. A página quase não engorda.

| Risco | O que faço |
|---|---|
| Muitas escolhas confundem | Um grupo por tela, três cartas por nível, e só abre uma novidade de cada vez |
| A primeira hora perde os botões grátis: Avançar, Estalar e Cortejo agora custam ponto | É o Diablo 4. A 1ª carta oferece sempre um botão novo enquanto houver espaço vazio. Medir a primeira fortaleza com o iniciante |
| Falta defesa sem as passivas | Primeira medida do piloto; depois a vida por nível |
| Corpo de graça e 15 no chão viram um botão só | Recarga de 1,5 s, teto de estouros, e o exército disputa os mesmos corpos |
| Exército de fogo ou frio pesa no celular | O estado só entra no 2º acerto; no máximo um efeito aceso por pessoa |
| Escolha fraca que a conta não vê | O piloto conta uso e quedas por escolha; troca-se a que ninguém sente |

**Palpite, até se jogar:** a Puxada de 3,5 m, os 15 corpos, a recarga de 1,5 s, a ordem dos níveis, e se três cartas bastam ao iniciante.

## Onde discordo da direção
1. **Passivas em pequenos grupos:** não. O Diablo 4 as tirou, e aqui eram o que menos se sentia.
2. **29 a 32 pontos "a rever":** ficam 32. O que faltava era valor por ponto, não pontos.
3. **Suprema no 8:** não, no 6, pelo motivo acima.
4. **Mais do que pedia:** o golpe da arma e o exército entram na árvore. Sem isso, quem joga pelo exército só teria dois botões para moldar.
5. **Duas especializações, e não uma:** com números corrigidos cabem na faixa, e são o que mais multiplica jeitos de jogar.
