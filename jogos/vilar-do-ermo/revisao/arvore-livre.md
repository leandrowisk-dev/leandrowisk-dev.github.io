# Árvore livre: o jogador monta a build

Decisão do Game designer, 26/12/2026. Obedece a três decisões do usuário: "quem vai montar é o jogador", "use a estrutura do Diablo 4" e o fim da guerra de cidades. Conferida com [`d4/mapa.md`](d4/mapa.md). Substitui `livro/arvore.md`, que só muda quando esta etapa for construída.

**Fechada em 30/12/2026 para o Programador.** Onde está cada coisa:
| O que | Onde |
|---|---|
| Fonte dos números e textos | `livro/dados/necromante/arvore_livre.json` |
| O que o jogo lê | `projeto/dados/arvore_livre.json` |
| Árvores dos pilotos | `projeto/testes/arvores_de_piloto.json`. Nunca à vista do jogador |
| Conta | `livro/livre.py`, com `livro/horda_no_papel.py` |

**Os números são conta.** Nada disto foi jogado. As tabelas entre marcas são escritas por `livre.py`: não se mexe nelas à mão.

## Em dez linhas
1. **Sai a aba Builds** e o botão que escrevia uma pronta. Entram 3 lugares para guardar as builds do próprio jogador.
2. **Grupos que abrem por nível,** como no Diablo 4: Básica, Principal, Exército, Corpos, Frio e brasa, Suprema.
3. **Cada habilidade:** graus de 1 a 5, um ajuste entre dois, outro ajuste entre dois, e uma transformação entre três. São 12 combinações por habilidade; hoje são 3. **São 91 escolhas.**
4. **O golpe da arma e o exército também se moldam.** Não gastam espaço na barra.
5. **As passivas saem da árvore.** Os efeitos que se sentiam viram ajustes.
6. **As especializações fazem de pedras-chave:** uma regra nova com um preço. Uma no nível 5, outra no 10. Não custam ponto.
7. **32 pontos no nível 30,** todos de nível. Uma build completa pediria 53: escolhe-se o que falta.
8. **Trocar é grátis** fora da luta, sempre.
9. **Quem está perdido** recebe 3 sugestões a cada nível, com o motivo escrito. Nunca uma build pronta.
10. **Dá para fazer já:** 9 habilidades de barra, com a Corrente do livro, o golpe, o exército e a Suprema. Nenhum modelo nem animação nova.

## Diablo 4, Path of Exile 2 e nós
| | Diablo 4 hoje | Path of Exile 2 | Nós |
|---|---|---|---|
| Forma | Seis grupos, abertos por nível | Um mapa enorme, igual para todas as classes | Seis grupos, abertos por nível |
| Dentro da habilidade | Três ramos: ajuste, ajuste, variante. Um de cada | De 2 a 5 encaixes de apoio | Igual ao Diablo 4: 2, 2 e 3 |
| Graus | Até 15, uns 10% cada | Nível da gema, até 20 | Até 5, de 5 a 8% cada |
| Elemento | A variante pode trocar a categoria | Alguns apoios somam elemento | A transformação pode trocar |
| Passivas | Saíram da árvore em 2026 | Pequenas, uma forte no fim de cada grupo | Saem |
| Regra com preço | Livro dos Mortos, só do Necromante | Pedras-chave | Especializações |
| Pontos | Até 83 | Um por nível, mais missões | 32 |
| Desfazer | Grátis | Custa ouro | Grátis |

**Fontes.** Os ramos, a troca de categoria, os 83 pontos e a saída das passivas: [Blizzard, Lord of Hatred](https://news.blizzard.com/en-gb/article/24267729/prepare-for-the-reckoning-lord-of-hatred-draws-near). Níveis dos grupos, 15 graus, desfazer grátis e tudo o que é do Path of Exile 2 vieram das páginas do Maxroll recolhidas de manhã. Não as reabri: o site não quer ferramentas automáticas. Não achei esses números em página oficial.

**O que não copiei, e porquê:** 15 graus de 10% (com 32 pontos seriam só enchimento); mapa gigante e nós de caminho (não cabem no celular, e o usuário escolheu a estrutura do Diablo 4).

## A estrutura
```
            Grau 1 --- 2 --- 3 --- 4 --- 5      (+1 vindo de peça)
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
| **2** | 1 | **Corrente do livro,** a segunda Principal. **Grupo Exército:** Avançar, Cortejo. Ajuste 1 da Básica e da Principal |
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
Tudo aqui sai de `arvore_livre.json`. "Já existe": o jogo já sabe fazer, talvez com outro número. O resto é novo, e o comportamento exato está em [O que cada escolha faz por dentro](#o-que-cada-escolha-faz-por-dentro). A coluna "(peça)" é o grau que só se alcança com uma peça.

<!-- ESCOLHAS -->
#### Golpe da arma
**Básica, abre no nível 1.** Sem botão a mais: é o Ataque.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| golpe_dano_pct | 0 | 6 | 12 | 18 | 24 | 30 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Enche mais mana | Cada golpe que acerta dá 30% mais mana | `golpe_mana` |
|  | Bate mais forte | O golpe fere 10% mais | `golpe_forte` |
| **Ajuste 2**, nível 4 | Bater protege | Acertar dá 6% menos dano recebido por 3 s | `golpe_protege` |
|  | Mais críticos | +4% de chance de crítico, em tudo o que é seu | `golpe_critico` |
| **Transformação**, nível 7 | Abre a guarda | O 4º acerto seguido na mesma pessoa a deixa Vulnerável por 2 s | `golpe_que_abre` |
|  | Embala | Cada queda: golpes 5% mais depressa por 5 s, até 3 vezes | `golpe_que_ceifa` |
|  | Aponta o alvo | Os lacaios atacam quem você acertou, com 20% mais dano, e ele se vira para eles por 2 s | `golpe_que_manda` |

#### Estilhaço de osso
**Principal, abre no nível 1.** Uma lasca em linha, a 7 m, atravessa 4 pessoas: 1,3 a 1,58 vezes o seu dano. Sangra.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dano_vezes | 1,3 | 1,37 | 1,44 | 1,51 | 1,58 | 1,65 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Vai e volta | Volta para a sua mão e fere outra vez, com 10% da força | `estilhaco_que_volta`, já existe |
|  | Mais larga | A lasca fica 1,2 vezes mais larga e atravessa mais 1 | `estilhaco_fura` |
| **Ajuste 2**, nível 3 | Custa menos | Custa 2 de mana a menos | `estilhaco_barato` |
|  | Marca mais fundo | Sangramento 100% mais forte. De gelo: Lentidão mais 1,5 s | `estilhaco_fundo` |
| **Transformação**, nível 5 | Três em leque | 3 lascas em leque, cada uma com 50% do dano, e atravessa 3 | `estilhaco_em_leque` |
|  | Fica cravada | Fica na pessoa por 6 s; o próximo Estalar, ou crítico, tira mais 20% | `estilhaco_que_crava`, já existe |
|  | Vira gelo | Vira frio: atrasa no 1º acerto, congela no 2º. Já não sangra | `estilhaco_de_gelo` |

#### Corrente do livro
**Principal, abre no nível 2.** Um raio em quem está à frente, que salta para mais 3: 1,35 a 1,63 vezes o seu dano, e cada salto perde um quarto.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dano_vezes | 1,35 | 1,42 | 1,49 | 1,56 | 1,63 | 1,7 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 2 | Salta mais uma | Pega mais 1 pessoa | `corrente_longa` |
|  | Mais forte na primeira | A primeira pessoa leva +25% de dano | `corrente_de_frente` |
| **Ajuste 2**, nível 3 | Custa menos | Custa 2 de mana a menos | `corrente_barata` |
|  | Prende os pés | Todos os que ela pega ficam 30% mais lentos por 2 s | `corrente_nos_pes` |
| **Transformação**, nível 5 | Volta à mão | O último salto acaba em você: escudo de 2% da vida por pessoa, por 4 s | `corrente_que_volta` |
|  | Pelo osso | Salta também pelos lacaios, sem os ferir: alcança 1,5 vezes mais longe e pega mais 1 pessoa | `corrente_no_osso` |
|  | Morde o mesmo | Sem mais ninguém perto, cada salto que sobra volta à mesma pessoa, com 15% da força | `corrente_presa` |

#### Os mortos se erguem
**Exército, abre no nível 1.** Sozinha: não gasta espaço nem mana.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| lacaio_dano_pct | 0 | 6 | 12 | 18 | 24 | 30 |
| lacaio_vida_pct | 0 | 5 | 10 | 15 | 20 | 25 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Pega dois | O golpe do lacaio pega também o vizinho, com 50% do dano | `erguer_larga`, já existe |
|  | Protegidos por você | Lacaio a até 4 m de você leva 20% menos dano | `erguer_junto`, já existe |
| **Ajuste 2**, nível 5 | Mortos dão vida | Cada queda feita por lacaio cura 1% da sua vida, até 2% por segundo | `erguer_cura` |
|  | Levantam outra vez | A cada 10 s, o lacaio que cai volta com 40% da vida | `erguer_teimosos`, já existe |
| **Transformação**, nível 7 | Mortos de gelo | O golpe dos lacaios vira frio: atrasa quem eles batem | `mortos_de_gelo` |
|  | Mortos em brasa | O golpe dos lacaios vira fogo e deixa Queimadura, com 50% da força. O Apagar cobra-a | `mortos_de_brasa` |
|  | Mortos apressados | Batem 33% mais depressa, com 25% menos vida | `mortos_depressa` |

#### Toque de avançar
**Exército, abre no nível 2.** O exército corre ao ponto e bate 110 a 138% mais forte por 4 a 5,6 s.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dura_s | 4 | 4,4 | 4,8 | 5,2 | 5,6 | 6 |
| dano_pct | 110 | 117 | 124 | 131 | 138 | 145 |
| velocidade_vezes | 1,4 | 1,45 | 1,5 | 1,55 | 1,6 | 1,65 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Dura mais | A ordem dura 1 s a mais | `avancar_dura` |
|  | Chegam inteiros | Sob a ordem, os lacaios levam 30% menos dano | `avancar_protege` |
| **Ajuste 2**, nível 5 | Marca o alvo | Quem está no ponto mirado leva 20% mais dos lacaios durante a ordem | `avancar_marca` |
|  | Quedas prolongam | Cada queda durante a ordem a faz durar mais 0,5 s, até 3 s | `avancar_quedas` |
| **Transformação**, nível 7 | Seguram o ponto | Quem está a 4 m do ponto só ataca lacaio por 3 s, e o golpe deles pega mais 2 ao lado, com 40% | `cerco` |
|  | Primeiro golpe pesado | O 1º golpe de cada lacaio vale 2,2 vezes e faz tropeçar; a ordem dura 40% menos | `carga`, já existe |
|  | Fazem uma roda | Voltam e cercam você por 3 s: 50% menos dano recebido, e quem entra fica lento. O bônus da ordem cai 30% | `roda`, já existe |

#### Cortejo
**Exército, abre no nível 2.** Ergue todos os corpos a até 7 m; os que passam do limite duram 12 a 20 s.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| extra_dura_s | 12 | 14 | 16 | 18 | 20 | 22 |
| vida_pct | 0 | 10 | 20 | 30 | 40 | 50 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 3 | Chama de mais longe | Ergue corpos 3 m mais longe, e mais 2 passam do limite | `cortejo_longe` |
|  | Custa menos | Custa 25 de mana a menos | `cortejo_barato` |
| **Ajuste 2**, nível 5 | Os a mais ficam | Os que passam do limite duram 8 s a mais | `cortejo_dura` |
|  | Erguer dá escudo | Cada corpo erguido dá escudo de 4% da vida por 8 s, até 16% | `cortejo_escudo` |
| **Transformação**, nível 7 | Volta depressa | Recarga 45% menor, mas ergue no máximo 2 | `cortejo_curto`, já existe |
|  | Grito de guerra | Todo o exército bate 40% mais por 8 s | `cortejo_de_guerra`, já existe |
|  | Vão-se com estrondo | Os que passam do limite correm e estouram no fim, com 50% do Estalar | `despedida`, já existe |

#### Estalar ossos
**Corpos, abre no nível 3.** Um corpo no chão estoura: 12 a 16 de dano em 3 a 3,32 m. Gasta o corpo, e nenhuma mana.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dano | 12 | 13 | 14 | 15 | 16 | 17 |
| raio | 3 | 3,08 | 3,16 | 3,24 | 3,32 | 3,4 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 4 | Alcança mais longe | O estouro fica 10% mais largo, e mais 1 pessoa leva o dano todo | `estouro_largo`, já existe |
|  | Mais forte no centro | Quem está a até 1,5 m do corpo leva +25% | `estouro_seco`, já existe |
| **Ajuste 2**, nível 6 | Estoura e se ergue | A cada 10 s, o corpo que estoura também se ergue como lacaio, se houver lugar | `estalar_corpo` |
|  | Grupo dá mana | Pegar 3 ou mais dá 9 de mana | `estalar_mana` |
| **Transformação**, nível 8 | Atordoa | Atordoamento por 1,5 s, com 25% menos dano | `estouro_que_prende`, já existe |
|  | Estoura duas vezes | Dois estouros de 74% do dano, com 0,6 s entre eles | `estouro_duplo` |
|  | Vira fogo | Vira fogo, e todos os que ele pega ficam com Queimadura | `estouro_de_brasa` |

#### Cova antiga
**Corpos, abre no nível 3.** Puxa para uma cova, a até 6 m, quem está a 3,5 a 4,5 m dela, e deixa um corpo.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| puxa_m | 3,5 | 3,75 | 4 | 4,25 | 4,5 | 4,75 |
| forca_pct | 0 | 10 | 20 | 30 | 40 | 50 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 4 | A terra cede | Quem foi puxado leva 20% mais dano do Estalar e da Principal por 4 s | `cova_cede` |
|  | Terra mole | Quem foi puxado fica 40% mais lento por 3 s | `cova_lama` |
| **Ajuste 2**, nível 6 | Num instante | O gesto leva metade do tempo, e a recarga é 2 s menor | `cova_depressa` |
|  | Puxa de mais longe | Puxa quem está 1,5 m mais longe, e fere cada um que puxa: 4 de dano | `cova_longe` |
| **Transformação**, nível 8 | Puxa duas vezes | 2 s depois puxa outra vez e deixa mais um corpo; a recarga sobe 20% | `cova_de_dois` |
|  | Levanta sozinho | O corpo se ergue em 2 s, com a vida cheia, mesmo com o exército cheio, por 10 s | `cova_que_ergue` |
|  | Caem dentro | Quem foi puxado cai dentro: Atordoamento por 1,5 s | `cova_que_prende`, já existe |

#### Sopro frio
**Elementos, abre no nível 4.** Um cone de 5 m: 22 a 38 de frio e 30 a 50% de Lentidão por 3 s. Quem já está lento congela.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dano | 22 | 26 | 30 | 34 | 38 | 42 |
| lentidao_pct | 30 | 35 | 40 | 45 | 50 | 55 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Chega mais longe | O sopro chega 2 m mais longe | `sopro_alcance` |
|  | Mais forte de perto | Quem está a até 2,5 m leva +35% | `sopro_de_perto` |
| **Ajuste 2**, nível 7 | O efeito fica mais | Lentidão mais 2 s, gelo mais 0,4 s, Queimadura 40% mais forte | `sopro_efeito` |
|  | Corpos dão mana | Cada corpo no sopro se desfaz e dá 10 de mana | `sopro_que_colhe`, já existe |
| **Transformação**, nível 9 | Congela na hora | Congelamento por 1,2 s em vez de Lentidão | `geada`, já existe |
|  | Vira uma faixa | Faixa reta de 8 m, com +30% de dano | `sopro_longo`, já existe |
|  | Vira fogo | Vira fogo: +35% de dano e Queimadura. Já não atrasa | `sopro_de_brasa` |

#### Vela posta
**Elementos, abre no nível 4.** Crava uma vela por 8 a 10 s: a cada segundo, 7 a 9 de fogo e Queimadura em duas pessoas a até 6 m. Duas velas no máximo.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| dano | 7 | 7,5 | 8 | 8,5 | 9 | 9,5 |
| dura_s | 8 | 8,5 | 9 | 9,5 | 10 | 10,5 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Atira mais longe | Atira 3 m mais longe, e +10% de dano | `vela_longe` |
|  | Queima ao cravar | Ao cravar, fere uma vez todos a até 2,5 m | `vela_acende` |
| **Ajuste 2**, nível 7 | Tomba no fim | Quando acaba, tomba: 14 de dano a até 3 m, e o efeito dela | `vela_que_cai`, já existe |
|  | Luz que protege | A até 4 m de uma Vela, você leva 8% menos dano | `vela_guarda` |
| **Transformação**, nível 9 | Atira em dobro | Atira o dobro das vezes e dura 40% menos | `vela_de_sete`, já existe |
|  | Anda com o exército | Vai nas costas do lacaio mais forte, com +15% de dano | `vela_que_anda`, já existe |
|  | Vira chama fria | Vira frio: atrasa, e congela quem já está lento | `vela_de_gelo` |

#### Apagar
**Elementos, abre no nível 4.** Quem arde a até 9 m perde de uma vez o que faltava arder, vezes 1 a 1,4, mais 8 a 16, e dá 8 de mana.

| Grau | 1 | 2 | 3 | 4 | 5 | 6 (peça) |
|---|---|---|---|---|---|---|
| resto_vezes | 1 | 1,1 | 1,2 | 1,3 | 1,4 | 1,5 |
| dano | 8 | 10 | 12 | 14 | 16 | 18 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 5 | Mais gente, mais dano | 8% mais dano por pessoa apagada, até 40% | `apagar_muitos` |
|  | Forte num só | Se só um arde, fere +70% | `apagar_um` |
| **Ajuste 2**, nível 7 | Devolve mais mana | 20 de mana por pessoa, até 70 | `apagar_mana` |
|  | Fumo nos olhos | Quem se apaga tropeça e fica 30% mais lento por 2 s | `apagar_fumo` |
| **Transformação**, nível 9 | Passa o lume | Cada um que se apaga acende um vizinho a até 2,5 m | `apagar_em_corrente`, já existe |
|  | Guarda a força | Metade da mana; cada um dá a você +2% de dano e 2% menos dano recebido por 6 s, até 5 vezes | `apagar_e_guardar`, já existe |
|  | Cobra as feridas | Vale também para o Sangramento: tira de uma vez o que faltava | `apagar_feridas` |

#### Ofício de trevas
**Suprema, abre no nível 6.** Sete velas andam com você e apagam-se uma por segundo: 14 a 18 de fogo a 3,5 m. A última: 50 a 66 a 6 m, e Atordoamento.

| Grau | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| dano | 14 | 15 | 16 | 17 | 18 |
| ultima.dano | 50 | 54 | 58 | 62 | 66 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 8 | Velas mais largas | Cada vela fere 1,5 m mais longe, e mais 1 pessoa leva o dano todo | `trevas_largas` |
|  | A contagem protege | Com velas acesas, você leva 25% menos dano | `trevas_guardam` |
| **Ajuste 2**, nível 10 | Velas dão mana | Cada vela que se apaga dá 10 de mana | `trevas_mana` |
|  | Último estrondo maior | A última vela fere +50% | `trevas_fecho` |
| **Transformação**, nível 11 | Dez velas | 10 velas, e não sete, uma por segundo | `trevas_lentas`, já existe |
|  | Cresce com as quedas | Cada queda na contagem soma 14% ao último estrondo, até 126% | `trevas_por_ele`, já existe |
|  | Somem com você | Com velas acesas, quem está a mais de 4 m não o vê | `trevas_no_livro`, já existe |

#### Ossário de pé
**Suprema, abre no nível 6.** Ergue a Besta do Ossário por 12 s. Pisa a cada 1,5 s: 20 a 26 a 3 m; o primeiro pisão atordoa. Ocupa 3 lacaios, que voltam depois.

| Grau | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| dano | 20 | 21 | 23 | 24 | 26 |
| vida_dela | 6 | 6,5 | 7 | 7,5 | 8 |

| Quando | Escolha uma | O que faz | id |
|---|---|---|---|
| **Ajuste 1**, nível 8 | Pisão mais largo | O pisão fere 0,7 m mais longe, e mais 1 pessoa leva o dano todo | `besta_larga` |
|  | À sombra dela | A menos de 5 m da Besta, você leva 25% menos dano | `besta_guarda` |
| **Ajuste 2**, nível 10 | Pisão dá mana | Cada pisão que acerta alguém dá 10 de mana | `besta_mana` |
|  | Mais tempo de pé | A Besta fica mais 4 s | `besta_dura` |
| **Transformação**, nível 11 | Besta que abraça | No primeiro pisão agarra o mais forte e segura-o por 4 s | `besta_que_abraca`, já existe |
|  | Besta que desaba | No fim cai para a frente: 60 de dano numa faixa de 6 m | `besta_que_desaba`, já existe |
|  | Besta da porta | Não anda: fica onde nasce, tapa a passagem e aguenta 2 vezes mais | `besta_da_porta`, já existe |
<!-- FIM ESCOLHAS -->

**Corpos:** 15 no chão; o mais velho some. Um grupo derrubado dá uma corrente de estouros. Se o celular não aguentar, vira monte de ossos com brilho, como diz `d4/1-luta.md`.
**Poderes lendários a acertar com isto:** *Osso que volta* fala do lacaio estalado, que já não há: passa a "o corpo estalado se ergue 5 a 3 s depois". *Cova funda* e *Geada que passa* ficam. *Estouro em cadeia* fica, a vigiar.

## As especializações: as nossas pedras-chave
São o lugar da ideia do Path of Exile 2: **mudam uma regra e cobram por isso.** Até duas, uma de cada família. Grátis, porque o preço está escrito nelas. Jogar sem nenhuma é válido.

| Família | Especialização | Regra nova | Preço |
|---|---|---|---|
| **Exército** | **Procissão** | O exército se ergue a cada 1 s, e não 3. Lacaios batem 8% mais, e cada queda feita por eles dá 5 de mana | O golpe fere 15% menos e enche 15% menos mana |
| **Corpo** | **Pira** | O Estalar gasta dois corpos, se houver: o segundo estoura a até 4 m, com 30% da força | O exército para de se erguer com 4 de pé, e o golpe enche 10% menos mana |
| **Mão** | **Mão Fria** | O golpe sai de longe, é de frio e atravessa três | O golpe fere 15% menos e enche 15% menos mana |

**Depois,** quando existirem no jogo: Abade e Silêncio (Exército), Cova Rasa (Corpo). Não estão nos dados do jogo.

- **Quanto valem,** contra não usar nenhuma, no nível 20:

<!-- ESPECS -->
| Especialização | Num só | Em 14 | Em 24 | Em 40 | Aguenta |
|---|---|---|---|---|---|
| Nenhuma | 100% | 100% | 100% | 100% | 100% |
| Procissão | 101% | 99% | 98% | 98% | 102% |
| Pira | 95% | 100% | 100% | 101% | 100% |
| Mão Fria | 97% | 100% | 100% | 100% | 103% |
| Procissão e Pira | 94% | 99% | 98% | 98% | 102% |
| Procissão e Mão Fria | 97% | 98% | 98% | 97% | 105% |
| Pira e Mão Fria | 91% | 100% | 100% | 100% | 103% |
<!-- FIM ESPECS -->

- **Preço igual não se soma duas vezes:** a mana do golpe nunca cai abaixo da metade.
- **Duas da mesma família não se juntam,** porque dizem o contrário uma da outra.
- **Já são 7 jeitos:** nenhuma, três sozinhas, três pares.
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

**O que se perde:** vida e defesa vindas da árvore. Quanto ao dano, ver a comparação com hoje em "O que a conta deu". A defesa é a primeira coisa a medir; se faltar, sobe a vida por nível, de 6 para 7.

## Peças com "+1 grau"
- A linha diz **"+1 grau em Estalar ossos".** Sai em cabeça, braços, pernas e pés, Raro ou melhor, no máximo uma por peça. Serve qualquer habilidade de barra, o Golpe e Os mortos se erguem. A Suprema, não.
- **Até +1 por habilidade, seja qual for.** Compra-se até o grau 5; a peça leva ao 6. Na Suprema, nenhum. Era +2, e estava em quase todas as combinações que passavam do teto.
- **Entra na base do golpe,** onde o grau já entra: não é um multiplicador novo.
- **Habilidade não aprendida:** a peça abre-a no grau 1, se o nível dela já abriu. Escolhas só depois de a aprender com ponto.
- **Tirar a peça** tira o grau; nenhum ponto se perde. Na tela, o grau da peça é uma conta de outra forma e diz de onde vem.
- **Metade destas linhas** sai para o que está na barra, a regra que os poderes já usam.
- **Já entra na conta** dos níveis 20 e 30.

## Quem não sabe por onde começar
1. **Ao subir de nível,** depois da luta, um aviso pequeno: "1 ponto". Tocar abre **3 cartas,** cada uma com o motivo escrito. Pode fechar e guardar o ponto. A regra está em [As 3 sugestões](#as-3-sugestões).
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
| Principal    |------------------------------------------| O estouro é de fogo, |
| Exército     | ESTALAR OSSOS   grau 3  o o o . .  [+]   | e todos os que pega  |
|>CORPOS     1 |------------------------------------------| ficam com            |
| Frio e brasa | [Alcança mais longe] [Forte no centro ]  | Queimadura           |
| Suprema      |    grupo                um alvo          |                      |
|--------------| [Estoura e se ergue] [Grupo dá mana   ]  | Agora:  14 de dano   |
| Especializ.  |    exército             mana             | Depois: 14, e arde   |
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
| | 2 de mana a      |  | O estouro é 10%  |  | 6% menos dano    |     |
| | menos            |  | mais largo       |  | por 3 s          |     |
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

## As quatro árvores dos pilotos
**Só para medir. Nunca à vista do jogador:** nenhuma tela, dica ou sugestão as lê, e `conferir.py` acusa se alguma parte do jogo abrir o arquivo. Cada uma traz os 32 pontos na ordem em que o nível os dá, por isso serve em qualquer nível.
| Árvore | Barra | Arma | Especializações | Como joga |
|---|---|---|---|---|
| **Manda** | Avançar, Estilhaço, Cortejo, Apagar | Cajado de fogo | Procissão, Mão Fria | Fica atrás dos mortos e marca o maior |
| **Estoura** | Estilhaço, Estalar, Cova, Sopro | Pá | Pira, Mão Fria | Junta o grupo e estoura os corpos no meio |
| **Queima** | Corrente, Vela, Apagar, Estalar | Tenebrário de fogo | Pira, Procissão | Acende todos e cobra no Apagar |
| **Aguenta** | Avançar, Corrente, Cova, Sopro | Pá de frio | Mão Fria, Procissão | Luta no meio, dentro da roda dos seus |

<!-- PILOTOS -->
| Árvore de piloto | Nível | Num só | Em 14 | Em 24 | Em 40 | Aguenta |
|---|---|---|---|---|---|---|
| Manda | 10 | 118% | 88% | 89% | 91% | 98% |
| Manda | 20 | 130% | 87% | 88% | 91% | 112% |
| Estoura | 10 | 87% | 135% | 142% | 136% | 109% |
| Estoura | 20 | 75% | 129% | 136% | 132% | 127% |
| Queima | 10 | 82% | 93% | 92% | 93% | 89% |
| Queima | 20 | 72% | 96% | 96% | 98% | 97% |
| Aguenta | 10 | 77% | 85% | 84% | 78% | 228% |
| Aguenta | 20 | 70% | 73% | 73% | 68% | 319% |
<!-- FIM PILOTOS -->

100% é o meio de quem joga com atenção, no mesmo nível.

## Equilíbrio: como se mede sem builds prontas
**O problema:** seis builds conhecidas não dizem nada sobre as milhares que os jogadores vão montar. Só escolher 4 das 9 habilidades e as especializações já dá 882 pontos de partida. Então a máquina monta por eles.

| Medida | Como | Meta |
|---|---|---|
| **Meio** | 36 barras e especializações **ao acaso**; peças e pontos ajustados com atenção | É o 100% |
| **Descuido** | 40 árvores **todas ao acaso,** só com peças razoáveis | A de um em cada dez não cai abaixo de 70% |
| **Pior combinação** | Busca automática livre, 6 vezes por casa da tabela: troca tudo e sobe | Até **150%** do meio que procura o mesmo |
| **Troca de uma só** | As mesmas árvores, mudando uma escolha | Ganha das irmãs em pelo menos uma situação; nada menos de 1%, nada mais de 12% |
| **Obrigatória** | Quantas vezes aparece nas piores combinações | Nenhuma em mais de 80% |

**As hordas entram assim:** `horda_no_papel.py` põe 14, 24 e 40 pessoas nos anéis de cerco de `horda.json`, 260 vezes cada, e conta quantas cada golpe pega. Com 24, dá um pouco menos do que o piloto mediu para as armas: a conta não exagera a favor do jogador.
**Níveis 5 e 10:** só as peças que o jogo tem. **20 e 30:** todas as do livro, existam ou não no jogo.

### O que a conta deu
<!-- PIOR -->
| Pior combinação, contra o meio | Nível 5 | Nível 10 | Nível 20 | Nível 30 |
|---|---|---|---|---|
| Num só | 140% | 139% | 138% | 146% |
| Em 14 | 127% | 139% | 143% | 140% |
| Em 24 | 142% | 147% | 144% | 134% |
| Em 40 | 138% | 139% | 141% | 137% |
| Aguentar | 129% | 132% | 128% | 145% |
| Dano e defesa | 130% | 129% | 127% | 122% |
<!-- FIM PIOR -->

<!-- MEIO -->
| O resto | Nível 5 | Nível 10 | Nível 20 | Nível 30 |
|---|---|---|---|---|
| Oito em cada dez, com atenção | 91 a 108% | 88 a 117% | 92 a 114% | 90 a 107% |
| Tudo ao acaso: a do meio | 94% | 86% | 85% | 82% |
| Tudo ao acaso: uma em dez fica abaixo de | 87% | 81% | 79% | 76% |
| Dano do meio por segundo, num só / 14 / 24 / 40 | 44 / 99 / 122 / 139 | 90 / 179 / 224 / 251 | 188 / 391 / 455 / 503 | 305 / 651 / 782 / 826 |
<!-- FIM MEIO -->

**Contra a árvore de hoje,** com as mesmas peças e no meio de cinco:
| | Nível 5: hoje, livre | Nível 10: hoje, livre |
|---|---|---|
| Dano num só, por segundo | 36, **39** | 57, **82** |
| Dano em cinco | 82, **78** | 119, **136** |
| Aguenta | 0,45, **0,42** | 0,53, **0,45** |

O dano fica perto ou acima do de hoje. **A resistência cai 6% no 5 e 16% no 10,** porque as passivas de defesa saem. É a primeira medida do piloto.

### Quanto vale cada escolha
Nível 20. É o que o dano (num só, e em hordas de 14, 24 e 40) ou a resistência ganha com um ponto naquela escolha.

<!-- TROCA -->
| Habilidade | Escolha | Num só | Em 14 | Em 24 | Em 40 | Aguenta | Ganha em |
|---|---|---|---|---|---|---|---|
| Golpe da arma | Enche mais mana | +2.6 | +2.6 | +2.3 | +2.3 | -0.0 | 14 |
|  | Bate mais forte | +3.2 | +2.5 | +2.7 | +2.8 | +0.0 | um só, 24, 40 |
|  | Bater protege | +0.0 | +0.0 | +0.0 | +0.0 | +4.7 | defesa |
|  | Mais críticos | +2.2 | +2.0 | +2.0 | +2.0 | +0.0 | um só, 14, 24, 40 |
|  | Abre a guarda | +3.1 | +1.1 | +1.1 | +1.2 | +0.0 | um só |
|  | Embala | +0.7 | +3.8 | +4.0 | +4.2 | -0.0 | 14, 24, 40 |
|  | Aponta o alvo | +3.0 | +1.2 | +1.0 | +0.9 | +4.7 | defesa |
| Estilhaço de osso | Vai e volta | +1.2 | +1.9 | +2.0 | +2.2 | +0.0 | um só, 14, 24 |
|  | Mais larga | +0.0 | +1.1 | +1.5 | +2.6 | +0.0 | 40 |
|  | Custa menos | +0.9 | +1.5 | +1.6 | +1.7 | -0.0 | 14, 24, 40 |
|  | Marca mais fundo | +2.5 | +1.3 | +1.4 | +1.5 | +0.0 | um só |
|  | Três em leque | -1.5 | -0.5 | +1.0 | +1.7 | +0.0 | 40 |
|  | Fica cravada | +1.6 | +1.0 | +1.0 | +1.1 | +0.0 | um só |
|  | Vira gelo | -1.8 | +2.5 | +1.8 | +0.9 | +1.2 | 14, 24, defesa |
| Corrente do livro | Salta mais uma | +0.0 | +2.7 | +2.7 | +2.5 | +0.0 | 14, 24, 40 |
|  | Mais forte na primeira | +3.4 | +2.0 | +1.8 | +1.6 | +0.0 | um só |
|  | Custa menos | +1.1 | +2.0 | +1.7 | +1.6 | -0.0 | um só, 14, 24, 40 |
|  | Prende os pés | +0.0 | +0.0 | +0.0 | +0.0 | +2.7 | defesa |
|  | Volta à mão | +0.0 | +0.0 | +0.0 | +0.0 | +8.1 | defesa |
|  | Pelo osso | +0.0 | +3.1 | +2.6 | +2.4 | +0.0 | 14, 24, 40 |
|  | Morde o mesmo | +4.3 | +0.5 | +0.4 | +0.4 | +0.0 | um só |
| Os mortos se erguem | Pega dois | +0.0 | +3.0 | +2.5 | +2.3 | +0.0 | 14, 24, 40 |
|  | Protegidos por você | +1.0 | +0.4 | +0.3 | +0.3 | +2.0 | defesa |
|  | Mortos dão vida | +0.0 | +0.0 | +0.0 | +0.0 | +5.6 | defesa |
|  | Levantam outra vez | +2.5 | +1.0 | +0.8 | +0.8 | +1.0 | um só |
|  | Mortos de gelo | +0.0 | +0.0 | +0.0 | +0.0 | +2.0 | defesa |
|  | Mortos em brasa | +6.2 | +2.3 | +2.2 | +2.2 | +0.0 | 14, 24, 40 |
|  | Mortos apressados | +6.6 | +1.8 | +1.6 | +1.4 | -1.2 | um só |
| Toque de avançar | Dura mais | +2.5 | +1.2 | +1.0 | +1.0 | +0.0 | um só, 14, 24 |
|  | Chegam inteiros | +0.9 | +0.4 | +0.3 | +0.3 | +2.4 | defesa |
|  | Marca o alvo | +1.1 | +0.2 | +0.2 | +0.2 | +0.0 | um só |
|  | Quedas prolongam | +0.0 | +3.0 | +2.7 | +2.5 | +0.0 | 14, 24, 40 |
|  | Seguram o ponto | +0.0 | +3.8 | +3.2 | +3.0 | +3.0 | 14, 24, 40 |
|  | Primeiro golpe pesado | +2.3 | +0.4 | +0.3 | +0.2 | +0.0 | um só |
|  | Fazem uma roda | -2.6 | -1.3 | -1.1 | -1.0 | +7.0 | defesa |
| Cortejo | Chama de mais longe | +0.8 | +1.6 | +1.4 | +1.2 | +1.8 | 14, 24, defesa |
|  | Custa menos | +1.4 | +1.5 | +1.3 | +1.3 | -0.0 | um só, 40 |
|  | Os a mais ficam | +1.4 | +0.6 | +0.5 | +0.4 | +0.0 | um só |
|  | Erguer dá escudo | +0.0 | +0.0 | +0.0 | +0.0 | +7.5 | defesa |
|  | Volta depressa | +1.7 | +0.7 | +0.6 | +0.6 | +2.5 | defesa |
|  | Grito de guerra | +4.1 | +1.8 | +1.5 | +1.4 | +0.0 | um só, 14 |
|  | Vão-se com estrondo | +0.0 | +1.7 | +2.4 | +2.9 | +0.0 | 24, 40 |
| Estalar ossos | Alcança mais longe | +0.0 | +2.8 | +4.0 | +4.0 | +0.0 | 14, 24, 40 |
|  | Mais forte no centro | +1.1 | +2.6 | +3.0 | +3.5 | +0.0 | um só |
|  | Estoura e se ergue | +1.8 | +0.7 | +0.6 | +0.5 | +0.0 | um só |
|  | Grupo dá mana | +0.0 | +1.4 | +0.9 | +0.6 | -0.0 | 14 |
|  | Atordoa | -1.0 | -3.0 | -3.2 | -3.5 | +3.5 | defesa |
|  | Estoura duas vezes | +1.8 | +1.9 | +1.9 | +1.8 | +0.0 | um só |
|  | Vira fogo | +1.5 | +3.5 | +3.8 | +4.3 | +0.0 | 14, 24, 40 |
| Cova antiga | A terra cede | +1.0 | +1.3 | +1.2 | +1.2 | +0.0 | 14, 24, 40 |
|  | Terra mole | +0.0 | +0.0 | +0.0 | +0.0 | +3.4 | defesa |
|  | Num instante | +1.3 | +1.1 | +1.2 | +1.3 | +0.3 | um só |
|  | Puxa de mais longe | +1.0 | +2.3 | +2.2 | +2.6 | +0.0 | 14, 24, 40 |
|  | Puxa duas vezes | +1.2 | +3.2 | +2.0 | +1.4 | -0.1 | 14, 24, 40 |
|  | Levanta sozinho | +2.9 | +1.2 | +1.0 | +0.9 | +0.0 | um só |
|  | Caem dentro | +0.0 | +1.6 | +1.2 | +0.9 | +4.5 | defesa |
| Sopro frio | Chega mais longe | +0.0 | +2.4 | +0.7 | +0.7 | +0.0 | 14 |
|  | Mais forte de perto | +2.2 | +2.2 | +2.9 | +3.0 | +0.0 | um só, 24, 40 |
|  | O efeito fica mais | +0.0 | +0.5 | +0.4 | +0.3 | +2.2 | defesa |
|  | Corpos dão mana | +1.2 | +0.5 | +0.2 | +0.2 | -0.0 | um só |
|  | Congela na hora | +0.0 | +1.4 | +1.1 | +0.8 | +4.4 | defesa |
|  | Vira uma faixa | +1.1 | +5.3 | +3.6 | +3.2 | +0.0 | **nada** |
|  | Vira fogo | +6.9 | +5.3 | +6.1 | +6.6 | +0.0 | um só, 14, 24, 40 |
| Vela posta | Atira mais longe | +2.1 | +2.5 | +2.1 | +2.0 | +0.0 | um só, 14 |
|  | Queima ao cravar | +0.0 | +2.3 | +2.7 | +2.8 | +0.0 | 24, 40 |
|  | Tomba no fim | +0.0 | +4.3 | +4.7 | +4.9 | +0.0 | 14, 24, 40 |
|  | Luz que protege | +0.0 | +0.0 | +0.0 | +0.0 | +3.9 | defesa |
|  | Atira em dobro | +2.2 | +3.1 | +2.7 | +2.5 | +0.0 | 14, 24, 40 |
|  | Anda com o exército | +3.7 | +1.5 | +1.3 | +1.3 | +0.0 | um só |
|  | Vira chama fria | -4.6 | -2.9 | -3.1 | -3.7 | +2.9 | defesa |
| Apagar | Mais gente, mais dano | +0.4 | +3.4 | +3.9 | +4.5 | +0.0 | 14, 24, 40 |
|  | Forte num só | +4.1 | +0.0 | +0.0 | +0.0 | +0.0 | um só |
|  | Devolve mais mana | +1.6 | +0.3 | +0.2 | +0.1 | +0.0 | um só |
|  | Fumo nos olhos | +0.0 | +0.0 | +0.0 | +0.0 | +2.9 | defesa |
|  | Passa o lume | +0.0 | +2.9 | +3.3 | +3.8 | +0.0 | 14, 24, 40 |
|  | Guarda a força | +0.3 | +2.7 | +3.0 | +3.1 | +4.0 | defesa |
|  | Cobra as feridas | +2.7 | +1.1 | +1.2 | +1.4 | +0.0 | um só |
| Ofício de trevas | Velas mais largas | +0.0 | +1.7 | +1.4 | +1.3 | +0.0 | 14, 24, 40 |
|  | A contagem protege | +0.0 | +0.0 | +0.0 | +0.0 | +2.6 | defesa |
|  | Velas dão mana | +1.9 | +0.6 | +0.4 | +0.2 | -0.0 | um só |
|  | Último estrondo maior | +0.0 | +1.6 | +1.6 | +1.6 | +0.0 | 14, 24, 40 |
|  | Dez velas | +0.0 | +2.3 | +2.5 | +2.5 | +0.0 | 14, 24 |
|  | Cresce com as quedas | +0.0 | +1.9 | +2.4 | +2.9 | +0.0 | 40 |
|  | Somem com você | +0.0 | +0.0 | +0.0 | +0.0 | +4.1 | defesa |
| Ossário de pé | Pisão mais largo | +1.4 | +1.1 | +1.1 | +1.1 | +0.4 | um só, 14, 24, 40 |
|  | À sombra dela | +1.4 | +1.1 | +1.1 | +1.1 | +0.4 | um só, 14, 24, 40 |
|  | Pisão dá mana | +1.2 | +1.3 | +1.2 | +1.2 | +0.4 | um só, 14, 24, 40 |
|  | Mais tempo de pé | +1.2 | +1.3 | +1.2 | +1.2 | +0.4 | um só, 14, 24, 40 |
|  | Besta que abraça | +1.6 | +1.4 | +1.5 | +1.5 | +0.6 | um só, 14, 24, 40 |
|  | Besta que desaba | +1.6 | +1.4 | +1.5 | +1.5 | +0.6 | um só, 14, 24, 40 |
|  | Besta da porta | +1.6 | +1.4 | +1.5 | +1.5 | +0.6 | um só, 14, 24, 40 |
<!-- FIM TROCA -->

### O que mudou para caber
| Peça | Era | Fica | Porquê |
|---|---|---|---|
| **Estouros e sopros em horda** | Todos levam tudo | **As 4 primeiras pessoas levam tudo; as outras, 10%** | Com 40 à volta, a área rendia sem fim: até 256% |
| Estalar | 16 a 24, raio até 3,6 m | **12 a 16, raio até 3,3 m** | Não custa mana e saía em 7 de cada 10 das piores |
| Estilhaço | 1,7 a 2,3 | **1,3 a 1,58** | O mesmo |
| Três botões de ferir na barra | Nada | **A Principal custa 15% mais mana.** Com quatro já eram 25% | Só ferir não pode ser a melhor resposta |
| Avançar | Até +180% de dano | **110 a 138%** | Passava num só, no 20 e no 30 |
| Grau de peça | Até +2 | **Até +1** | O mesmo |
| Vela posta | Uma pessoa por chama | **Duas** | Era a mais fraca numa horda |
| Foice de Guerra | 8 pessoas por giro | **5** | A culpada dos 155%, com a Meia-lua. Ainda não está no jogo |
| Meia-lua de São João | O giro volta com 40% | **20%** | Idem |
| Lasca dobrada | 1 tiro de graça em cada 9 a 7 | **1 em 14 a 11** | Idem |
| Carta sem Resposta | A 2ª variação vale metade | **Um terço** | Idem |
| Elo solto | 50 a 80% outra vez | **18 a 27%** | Com a Corrente nova. Ainda não está no jogo |

**As 6 fracas e as 2 à sombra da irmã:**
| Escolha | Era | Fica |
|---|---|---|
| Mortos em brasa | Mal se via | Sem preço no dano; Queimadura a 50%, e conta para o Apagar |
| Marca o alvo | 20% | 30% |
| Custa menos (Cortejo) | 35 de mana | 25 |
| Corpos dão mana (Sopro) | 4 | 10 |
| Devolve mais mana (Apagar) | 13, até 50 | 20, até 70 |
| O corpo rende mais (Cova) | Mana, que batia no teto de 5 por segundo | **Trocada:** *A terra cede*, 20% mais dano do Estalar e da Principal em quem foi puxado |
| Aponta o alvo | Só dano, e perdia | 20% mais dano **e** o alvo se vira para os lacaios |
| Grito de guerra | 30% | 40% |

Também troquei *Quedas dão mana*, do Avançar, por *Quedas prolongam*: a mana batia no mesmo teto. Pela mesma razão, *Mortos dão mana* passou a *Mortos dão vida*. *Puxa de mais longe* também fere, porque só o alcance não se sentia.

### O que continua fraco ou por vigiar
- **As especializações quase não mudam o dano:** de 91 a 105%. Mudam o modo de jogar, e é isso que o piloto tem de confirmar. A Pira é a mais fraca: perde 5% num só e ganha 1% em 40.
- **Quem só se defende aguenta demais:** a árvore *Aguenta* chega a 3 vezes o meio no nível 20, por 30% menos dano. Se em jogo ninguém a derruba, corta-se primeiro *Fazem uma roda* e o escudo da Corrente.
- **O Estilhaço está em 78% das piores combinações,** no limite de 80%.
- **Estas escolhas valem pouco** (1 a 1,5%): *Custa menos* do Estilhaço, da Corrente e do Cortejo, *Corpos dão mana*, *Devolve mais mana*. Mana é difícil de sentir na conta. Se o piloto não as sentir, trocam-se.

### Regras para não quebrar
1. Quem escolhe entra na **base** ou na soma "como se joga" que já existem. Nenhum multiplicador novo.
2. Mana devolvida por escolhas: teto de 5 por segundo para a soma de todas, e de 15 por golpe. **Exceção:** a mana do próprio Apagar não passa pelo teto por golpe, como hoje; tem o seu, de 30, ou 70 com *Devolve mais mana*.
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
| Bruxa do Fogo | Arma | Fogo | Fumo, Lume, Cinza ([a dela](arvore-bruxa-do-fogo.md)) | Os Fechados |
| Clérigo Sombrio | Arma | A definir | Rol, Tulha | Quem cai assentado |
| Caçador Sombrio | Arma | Tiro | Sombra, Trilho, Armadilha | Os perdidos |

**As outras 16 habilidades do Necromante** entram nestes grupos, uma a uma, cada uma com o seu 2 + 2 + 3: Corrente do livro na Principal; Mandador e Ceifa no Exército; Vala, Bolor, De cova a cova, Costelas e Mó nos Corpos; Drenar, Chão de vidro, Pegada fria e Rasto de cera em Frio e brasa. Mortalha, Alcunha, Calar e Cinza nos olhos formam um grupo novo, **Maldições,** quando a primeira ficar pronta. As três variações que cada uma já tem viram transformações.

## Jogo salvo antigo
Versão **11 para 12**, em `guardar.gd`: `_de_11_para_12`. Corre em **cada um dos três heróis** e também no código de cópia. O arquivo de antes fica guardado como `mundo-v11.json`, como em toda migração.
1. **Todos os pontos voltam,** pelo nível: nível − 1, mais 1 no 4, no 8 e no 12. São 5 no nível 5, 14 no 12 e 32 no 30. Se o herói tinha mais do que isso, entre gastos e soltos, fica com o que tinha.
2. **Ninguém acorda com a barra vazia:** as habilidades que estavam na barra, e a Suprema se a tinha, voltam aprendidas no grau 1, pagas com 1 ponto cada, na ordem da barra. Se faltar ponto, para ali. Estilhaço não custa.
3. **A especialização** escolhida volta escolhida, de graça. Nível 10 ou mais: o segundo lugar fica vazio e a tela avisa.
4. **Não voltam:** graus, variações e passivas. Os pontos deles estão soltos.
5. **Não se tocam:** nível, peças, Livro, ouro, lacaios. Quem tinha mais lacaios do que o nível daria fica com eles.
6. `provando` apaga-se. Id que a árvore nova não conhece apaga-se sem erro.
7. **Aviso, uma vez por herói:** "A árvore mudou. Os seus pontos voltaram. Trocar é grátis." O botão abre a árvore.

## Lista para o Programador
Um passo por vez; o jogo joga-se no fim de cada um. **Antes:** etapa 1 do mapa pronta (Estalar por corpo, Puxada, Estilhaço que atravessa 4, fim da guerra).

| # | Passo | Pronto quando |
|---|---|---|
| **1** | **Ler os dados.** `jogo/arvore.gd` abre `dados/arvore_livre.json` em vez de `arvore.json` e monta os nós que a tela já espera: habilidade → `tipo: habilidade`, `galho` = `grupo`; escolhas dos ramos `ajuste_1` e `ajuste_2` → `tipo: ajuste`, com `de` = habilidade; `transformacao` → `tipo: transformacao`; especializações → `tipo: caminho`. `do_grupo` junta `Golpe` e `Os mortos se erguem` como páginas próprias (`tipo: molde`) | Os testes da árvore passam com as regras novas |
| **2** | **Pontos e compra.** `jogo/heroi.gd`: tabela de pontos, 5 graus, uma escolha por ramo, trocar grátis fora da luta, até 2 especializações de famílias diferentes, grau de peça até +1, nenhum na Suprema. Tirar o ponto de aprender devolve todos os da habilidade | Em 200 árvores sorteadas, comprar e tirar tudo devolve os mesmos pontos |
| **3** | **Jogo salvo 11 para 12** | Todos os arquivos dos testes abrem, os três heróis migram e nenhum perde ponto |
| **4** | **Números das habilidades e os graus.** `Frade.regra_de`: de 3 valores passa a 5, mais 1 de peça. O valor vem de `graus`, não de `por_grau`. **As regras novas de conta:** `area` e `principal_mais_cara` | Um teste por habilidade: grau 1, 5 e 6 dão o número do arquivo |
| **5** | **Escolhas que são só número** (lista A, abaixo) | Um teste por escolha: com ela muda, sem ela não |
| **6** | **Trocas de elemento** (lista B) | O elemento lê-se sem cor, numa foto |
| **7** | **Regras do golpe e do exército** (lista C) | Um teste por escolha; a foto de peso não piora com 40 |
| **8** | **Regras das outras habilidades** (lista D) | Um teste por escolha |
| **9** | **Corrente do livro** (secção própria) | Salta como no quadro, em 14, 24 e 40 |
| **10** | **Especializações** | Os três pares jogam-se; a Pira avisa se não há Estalar na barra |
| **11** | **Bateria** com as quatro árvores dos pilotos e 12 sorteadas | Tabela entregue ao Game designer **antes** de seguir |
| **12** | **Tela, 3 cartas, provar, minhas builds.** Sai a aba Builds e o botão que escrevia uma pronta | Comprar qualquer escolha em 3 toques; em 200 árvores sorteadas, nenhuma carta sugere algo que não funciona |
| **13** | **Linha "+1 grau"** nas peças | Vestir muda o grau na tela; tirar devolve; nunca passa de +1 |
| **14** | **Limpar:** apagar `arvore.json`, `builds` da tela e o que os lia; o livro (`arvore.md`) passa a descrever esta árvore | `conferir.py` sem erro |

**Se faltar tempo,** corta-se o provar e a linha "+1 grau". Não se corta: as transformações, as sugestões e as minhas builds.

## O que cada escolha faz por dentro
**Como se lê `muda`:** é a regra que `_variar` já segue. `x_vezes` multiplica `x`; `x_mais` soma; nome igual troca o valor. O que não casar com um campo da habilidade é regra nova, e está nas listas B, C e D pelo `id`.

**Regras que valem para todas**
1. **Área (`regras.area`).** Em cada estouro, sopro, tombo ou vela da Suprema, ordena-se quem foi pego por distância ao centro. As 4 primeiras levam o dano todo; as outras, 10%. **Estado, tropeço e puxão valem para todas, por inteiro.** `cheia_mais` soma às 4. Não vale para o golpe, o Estilhaço, a Corrente, a Vela que atira nem o Apagar: esses já têm limite próprio. Alvo travado conta sempre como o primeiro.
2. **Principal mais cara (`principal_mais_cara`).** Conta-se na barra quem tem o papel de ferir. Com 3, a Principal custa 15% mais; com 4, os 25% de hoje. O preço na tela já é o final.
3. **Duas Principais na barra** são permitidas. Contam as duas como ferir.
4. **Ordem do elemento:** peça, transformação, nascença. No golpe: arma, Mão Fria. Trocar o elemento troca o estado que ela põe, com a regra do 2º acerto de sempre.
5. **Escudo:** se dois dão escudo, vale o maior; um não soma ao outro. Desconta-se antes da vida e some no fim do tempo. Aparece como faixa clara sobre a vida.
6. **Menos dano recebido** destas escolhas entra na mesma soma e no mesmo teto de hoje.
7. **Tempo do efeito** conta-se do último acerto e não acumula, salvo onde diz `pilha`.

**A. Só número.** Bastam `_variar` e o campo que já existe: `golpe_mana`, `golpe_forte`, `golpe_critico`, `estilhaco_que_volta`, `estilhaco_fura`, `estilhaco_barato`, `corrente_longa`, `corrente_barata`, `avancar_dura`, `cortejo_longe`, `cortejo_barato`, `cortejo_dura`, `cortejo_curto`, `estouro_largo`, `estouro_seco`, `cova_depressa`, `sopro_alcance`, `sopro_longo`, `vela_longe`, `vela_que_cai`, `vela_de_sete`, `trevas_largas`, `trevas_fecho`, `trevas_lentas`, `trevas_por_ele`. Os que mudam mana nunca a deixam abaixo de 1. `cova_depressa`: `gesto_vezes` encurta a animação e o instante do efeito, os dois.

**B. Troca de elemento**
| id | Exatamente |
|---|---|
| `estilhaco_de_gelo` | Lentidão no 1º acerto na pessoa, Congelamento no 2º, com a espera de 6 s. Deixa de sangrar |
| `mortos_de_gelo`, `mortos_de_brasa` | O golpe do lacaio passa a ter o elemento, **sem o preço de dano que a peça cobra.** Gelo: só Lentidão, nunca congela. Brasa: Queimadura com 50% da força. Peça com elemento no exército manda mais do que isto |
| `estouro_de_brasa` | O estouro é de fogo; Queimadura em todos os que pega, também nos que levam 10% |
| `sopro_de_brasa` | Fogo, +35% de dano, Queimadura; não atrasa nem congela. *O efeito fica mais* passa a valer para a Queimadura |
| `vela_de_gelo` | A chama atrasa; em quem já está lento, congela |

**C. Golpe e exército**
| id | Gatilho | Efeito e limite |
|---|---|---|
| `golpe_protege` | Golpe da arma acerta alguém | 6% menos dano por 3 s. Renova, não soma |
| `golpe_que_abre` | 4º acerto seguido na mesma pessoa | Vulnerável por 2 s e a conta volta a zero. Bater noutro alvo principal, ou 2 s sem acertar, zera. No chefe também vale |
| `golpe_que_ceifa` | Qualquer queda a até 10 m dele, de quem for | Animação do golpe 5% mais rápida por 5 s; até 3 vezes; cada queda renova o tempo |
| `golpe_que_manda` | Acerto do golpe | O alvo principal fica marcado por 2 s: lacaios sem ordem de Avançar vão a ele e batem 20% mais nele; ele ataca o lacaio mais perto. Elite vira 1 s; chefe leva os 20%, mas não vira. É uma marca: vale a maior |
| `erguer_larga` | Golpe de lacaio acerta | 50% do dano à pessoa mais perto do alvo, a até 1,5 m |
| `erguer_junto` | Lacaio a até 4 m do herói | 20% menos dano no lacaio. Mede-se a cada 0,5 s |
| `erguer_cura` | O golpe que derrubou foi de lacaio | Cura 1% da vida máxima, até 2% por segundo ao todo. Não passa pela poção |
| `erguer_teimosos` | Lacaio cai, e passaram 10 s desde o último que voltou | Volta em 2 s com 40% da vida no mesmo sítio. Não deixa corpo enquanto espera. Um de cada vez no exército todo |
| `mortos_depressa` | Sempre | Animação de ataque 33% mais rápida, vida 25% menor |
| `avancar_protege` | Enquanto dura a ordem | 30% menos dano nos lacaios |
| `avancar_marca` | Ao dar a ordem | A pessoa mais perto do ponto leva 20% mais dos lacaios até a ordem acabar. Se cai, a marca passa à mais perto dela |
| `avancar_quedas` | Queda enquanto dura a ordem | +0,5 s de ordem, até +3 s. Não mexe na recarga, que já corre |
| `cerco` | Ao chegarem ao ponto | Quem está a 4 m só ataca lacaio por 3 s; e, enquanto dura a ordem, o golpe deles pega mais 2 ao lado, com 40%. **Já não perde dano.** Chefe não vira |
| `carga`, `roda` | Como no jogo de hoje | Só os números novos |
| `cortejo_escudo` | Corpos erguidos pelo Cortejo | Escudo de 4% da vida por corpo, até 16%, por 8 s |
| `cortejo_de_guerra` | Ao usar, mesmo sem corpo | Exército +40% de dano por 8 s. É um ânimo: vale o maior |
| `despedida` | Fim do tempo dos que passam do limite | Como hoje, com 50% do Estalar. Gasta o teto de 4 estouros por segundo |

**D. As outras habilidades**
| id | Exatamente |
|---|---|
| `estilhaco_fundo` | O Sangramento que ela põe tira o dobro. Se ela é de gelo: Lentidão +1,5 s |
| `estilhaco_em_leque` | 3 lascas a 40° de ponta a ponta, 48% cada, 3 pessoas cada. A mesma pessoa pode levar mais de uma, encostada. Se também volta, voltam as três, com 10% dos 48% |
| `estilhaco_que_crava` | Uma lasca por pessoa, 6 s. O próximo Estalar que a pegue, ou crítico, tira 20% do dano da lasca e gasta-a |
| `estalar_corpo` | No máximo uma vez a cada 10 s: o corpo estoura e, se há lugar no exército, ergue-se em 1 s |
| `estalar_mana` | Um estouro que pega 3 ou mais dá 9 de mana, com os tetos. O segundo estouro da mesma vez não dá |
| `estouro_que_prende` | −25% de dano; Atordoamento por 1,5 s, com a espera de 6 s |
| `estouro_duplo` | 74% agora e 74% passados 0,6 s, no mesmo ponto; quem saiu não leva. Um corpo só. Conta como 2 no teto de 4 por segundo |
| `cova_cede` | Quem foi puxado leva 20% mais do Estalar, do Estilhaço e da Corrente por 4 s |
| `cova_longe` | Puxa a até +1,5 m. Cada pessoa puxada leva 4 de dano de osso ao chegar, uma vez; a regra das 4 vale |
| `cova_lama` | Lentidão de 40% por 3 s em quem foi puxado |
| `cova_de_dois` | 2 s depois, a mesma cova puxa outra vez, com o mesmo raio, e larga o 2º corpo |
| `cova_que_ergue` | O corpo da cova ergue-se em 2 s, com a vida cheia, **mesmo com o exército cheio;** o que passa do limite dura 10 s |
| `cova_que_prende` | Atordoamento por 1,5 s em quem foi puxado, com a espera de 6 s |
| `sopro_de_perto` | A até 2,5 m, +35% de dano |
| `sopro_efeito` | Lentidão +2 s; congelados +0,4 s; se virou fogo, Queimadura +40% |
| `sopro_que_colhe`, `geada` | Como no jogo de hoje, com 10 de mana por corpo e 1,2 s |
| `vela_acende` | Ao cravar, uma vez, o dano de uma chama em todos a até 2,5 m, e Queimadura. A regra das 4 vale |
| `vela_guarda` | Herói a até 4 m de uma vela dele: 8% menos dano. Duas velas não somam |
| `vela_que_anda` | Como hoje, +15% de dano. Sem lacaio de pé, crava no chão. Se o lacaio cai, passa ao mais forte |
| `apagar_muitos` | Contam-se primeiro os que ardem; todos levam +8% por pessoa, até +40% |
| `apagar_um` | Só se exatamente uma pessoa arde: +70% |
| `apagar_mana` | 20 por pessoa, até 70, em vez de 8 até 30 |
| `apagar_fumo` | Quem é pequeno tropeça; todos ficam 30% mais lentos por 2 s |
| `apagar_em_corrente` | Cada apagado acende **um** vizinho a até 2,5 m que não ardia. Os acesos assim não se apagam na mesma vez |
| `apagar_e_guardar` | Metade da mana; por apagado, +2% de dano e 2% menos dano recebido por 6 s, até 5 |
| `apagar_feridas` | Quem sangra conta como quem arde, também para a mana. Tira o que faltava sangrar, com o mesmo `resto_vezes`, e a ferida acaba. Quem tem as duas leva as duas, e conta uma vez |
| `trevas_guardam` | Enquanto houver vela acesa, 25% menos dano |
| `trevas_mana` | Cada vela que se apaga dá 10 de mana, com o teto por segundo |
| `trevas_no_livro` | Como hoje: a mais de 4 m não o veem enquanto houver vela |

### Corrente do livro, a segunda Principal
**Para quê:** o Estilhaço pede fila e mira; a Corrente pega gente espalhada, sem alinhar. O Estilhaço ganha num só e em fila.
| Campo | Valor |
|---|---|
| Abre | Nível 2, 1 ponto. 25 de mana, sem recarga, elemento raio |
| Dano | 1,35 / 1,42 / 1,49 / 1,56 / 1,63 vezes o dano base (1,7 com peça) na primeira pessoa; **cada salto leva um quarto a menos do que o anterior** |
| Primeira pessoa | O alvo travado, se está a até 6 m; senão, quem estiver mais perto da mira num cone de 60° e 6 m. Ninguém: não sai e não gasta |
| Saltos | 3, cada um para quem ainda não levou, o mais perto a até 4 m. Sem ninguém, acaba ali. 0,06 s entre saltos |
| Estado | Nenhum. O jogo ainda não tem Paralisia, e ela não a finge. Ferro leva mais e palha menos, pela tabela de matérias |
| Chefe e elite | Levam como toda a gente. Perante os poderes das elites, porta-se como o Estilhaço |
| Gesto | `cast`, efeito aos 0,42 s, livre aos 0,70 s: o do Estilhaço |

| id | Exatamente |
|---|---|
| `corrente_longa` | +1 salto |
| `corrente_de_frente` | +25% só na primeira pessoa; os saltos contam do valor sem o bônus |
| `corrente_barata` | 23 de mana, e não 25 |
| `corrente_nos_pes` | Lentidão de 30% por 2 s em cada um que ela pega |
| `corrente_que_volta` | Depois do último salto, o raio vem a ele: escudo de 2% da vida por pessoa diferente que ela pegou, por 4 s |
| `corrente_no_osso` | O salto pode passar por **um** lacaio entre duas pessoas: não o fere e não gasta salto. Cada salto vai até 6 m, e há +1 salto |
| `corrente_presa` | Só se não há mais ninguém ao alcance: cada salto que sobra volta à última pessoa, com 15% da força da primeira. Vale no chefe |

## As 3 sugestões
**Quando:** ao subir de nível, fora da luta. **Quais:** uma carta de cada tipo, nesta ordem. A regra e as frases estão em `arvore_livre.json`, em `sugestoes`; a tela só as preenche.

| Carta | Escolhe a primeira que servir | Motivo escrito |
|---|---|---|
| **1. Mais do que você usa** | Transformação aberta da habilidade mais usada; depois ajuste dela; depois escolha do Golpe, se mais de 40% do dano veio da arma; depois um grau da que mais derrubou | "É a que você mais usa: 34 vezes neste nível" |
| **2. Combina com você** | Escolha que aproveita um estado que ele já põe; que põe um que ele já aproveita; que serve a especialização; que uma peça vestida já melhora | "Mortos em brasa deixa Queimadura, e Apagar aproveita" |
| **3. O que lhe falta** | Espaço vazio na barra: a habilidade que acende mais luzes apagadas; a Suprema; defesa, se morreu ou passou mais de 25% da luta abaixo de 40% da vida; mana, se faltou em mais de 25% do tempo; limpar grupo; a etiqueta que ele menos tem | "Há um espaço vazio na barra. Cova antiga: Junta gente" |

- **Nunca sugere:** o que está fechado pelo nível; escolha de habilidade fora da barra; o que aproveita algo que nada nele produz; a mesma que recusou nos dois últimos níveis; duas da mesma habilidade.
- **Carta sem nada que sirva** passa ao tipo seguinte. Sem três, mostra duas.
- **Empate:** a primeira na ordem do arquivo. Nunca ao acaso, para o teste poder conferir.
- **Não é uma build pronta:** cada carta olha só para o que ele fez e escolheu. Nenhuma lista de fim de jogo.
- **`usos`, dano, quedas, mana em zero e pancadas** contam-se por nível, na memória; ao subir, zeram. Não entram no jogo salvo.

**Para a arte, só por código:** lasca branca e fria; raio da Corrente em linha quebrada, com um ponto forte em quem é atingido; estouro em laranja; chama azulada da vela; faísca ou geada na arma dos lacaios; riscos de pó que correm para a cova. Forma primeiro, cor depois. Nenhum círculo cheio no chão: isso é só aviso de inimigo.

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
**Custo:** é a maior mudança desde a árvore de hoje: 84 escolhas, das quais 25 o jogo já sabe fazer, quase sempre com outro número. Nenhum modelo, animação ou personagem. A página quase não engorda.

| Risco | O que faço |
|---|---|
| Muitas escolhas confundem | Um grupo por tela, três cartas por nível, e só abre uma novidade de cada vez |
| A primeira hora perde os botões grátis: Avançar, Estalar e Cortejo agora custam ponto | É o Diablo 4. A 1ª carta oferece sempre um botão novo enquanto houver espaço vazio. Medir a primeira fortaleza com o iniciante |
| Falta defesa sem as passivas | Primeira medida do piloto; depois a vida por nível |
| Corpo de graça e 15 no chão viram um botão só | Recarga de 1,5 s, teto de estouros, 4 pessoas em cheio, e o exército disputa os mesmos corpos |
| **Estalar e Estilhaço mais fracos do que hoje** fazem o campo e as cidades, já medidos, ficar mais longos | O piloto repete a bateria com o motor novo antes de se mexer em mais nada |
| Exército de fogo ou frio pesa no celular | O estado só entra no 2º acerto; no máximo um efeito aceso por pessoa |
| Escolha fraca que a conta não vê | O piloto conta uso e quedas por escolha; troca-se a que ninguém sente |

**Palpite, até se jogar:** a Puxada de 3,5 m, os 15 corpos, a recarga de 1,5 s, a ordem dos níveis, e se três cartas bastam ao iniciante.

## Onde discordo da direção
1. **Passivas em pequenos grupos:** não. O Diablo 4 as tirou, e aqui eram o que menos se sentia.
2. **29 a 32 pontos "a rever":** ficam 32. O que faltava era valor por ponto, não pontos.
3. **Suprema no 8:** não, no 6, pelo motivo acima.
4. **Mais do que pedia:** o golpe da arma e o exército entram na árvore. Sem isso, quem joga pelo exército só teria dois botões para moldar.
5. **Duas especializações, e não uma:** com números corrigidos cabem na faixa, e são o que mais multiplica jeitos de jogar.
