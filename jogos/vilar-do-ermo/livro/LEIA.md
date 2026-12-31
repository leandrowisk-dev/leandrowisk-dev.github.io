# O livro de Vilar do Ermo
Fonte única do que é do jogador: classes, armas, armaduras, joias, atributos, elementos, árvore e combate. Ideia nova entra no capítulo dono do assunto. **Desenho de 2026-12-24; classes e armas refeitas em 2026-12-25; vida, mana, itens e nomes refeitos no mesmo dia, depois da revisão (`../revisao/plano.md`).** Os números novos são conta ou palpite: ninguém os jogou.

## Como tudo se liga
```
 CLASSE  quem eu sou, e como eu tomo a cidade
   |
 ÁRVORE  como eu cresço e o que escolho ---> HABILIDADE o que eu faço ---> ULTIMATE a hora que muda a luta
   |                                               |
 ATRIBUTO em que eu sou forte                      v
   |                                    ESTADO o que acontece com quem eu acerto <--- ELEMENTO
 ARMA como eu bato e encho a mana ----------------^        |
 ARMADURA como eu aguento e me movo                        v
 JOIA o que falta à build --------------------> SINERGIA por que tudo junto vale mais ---> COMBATE a conta
```
**Em três linhas.** Algo meu põe um estado em alguém. Outra coisa minha aproveita esse estado, e o golpe sai crítico. Atributo, peça e joia dizem qual das duas coisas eu faço melhor. **O golpe enche a mana, a habilidade gasta, e a vida só volta com poção ou item.**

## Quem manda em quê
| Assunto | Capítulo | Catálogo em `dados/` |
|---|---|---|
| Encaixes, raridade, Poder, lendários, únicos | [equipamentos](equipamentos.md) | `<classe>/poderes`, `<classe>/unicos`, `comum/poderes`, `comum/jogo/pecas` |
| Ouro, Ferro, mercadora, Ferreiro, bolsa e baú | [ouro e mosteiro](ouro-e-mosteiro.md) | `comum/jogo/ouro` |
| Lendários, Gravar, Livro de poderes, e o que entra na etapa 2 | [lendários e Ultimate](lendarios-e-ultimate.md) | `comum/jogo/lendarios` |
| As quatro classes de arma de cada classe, o golpe de cada tipo, a mão esquerda, as pegas | [armas](armas.md) | `<classe>/armas`, `comum/pegas`, `comum/elemento_da_arma` |
| As armaduras e as famílias de peça | [armaduras](armaduras.md) | `<classe>/armaduras` |
| Anéis e amuleto | [joias](joias.md) | `comum/jogo/joias` |
| **Vida, mana, poção, esquiva,** os quatro primários, as linhas das peças | [atributos](atributos.md) | `comum/jogo/recurso`, `comum/jogo/atributos`, `comum/jogo/pecas` |
| Elementos, os dez estados, quem é fraco a quê | [elementos](elementos.md) | `comum/estados`, `comum/jogo/elementos` |
| Pontos, níveis, especializações, habilidades e o que custam, Ultimates, tela | [arvore](arvore.md) | `<classe>/arvore`, `<classe>/habilidades` |
| Quem produz e quem aproveita | [sinergia](sinergia.md) | campos `produz` e `aproveita` de todos |
| A fórmula, tetos, dano por segundo, builds medidas | [combate](combate.md) | `comum/jogo/combate`, `<classe>/builds` |
| As seis classes, o que falta, o molde de classe nova | [classes](classes.md) | `<classe>/classe`, `comum/metas` |

**Desenhos por fazer:** [conceitos](conceitos.md), o pedido de concept art de cada peça. O usuário aprova antes de qualquer modelo.

Fora do livro, cada um com o seu dono:
| Documento | Manda em |
|---|---|
| `../gdd.md`, `../gdd-fatia-1.md` | O vale que já se joga |
| `../builds.md` | O Tormento, as Masmorras de Pesadelo, a ordem de construir, o que se salva |
| `../combate.md` | O que já foi **medido** no jogo. Diário de outro setor |
| `../defesas.md`, `../resistencia.md` | Defesas da cidade; a resistência entre as cidades |
| `../expansao.md`, `../mundo.md`, `../mundo-vivo.md`, `../eventos.md` | Mundo, lugares, gente, eventos |
| `../encomendas.md`, `../tecnica.md`, `../plano-conjunto.md` | Pedidos aos outros setores; motor; plano |
| `../revisao/plano.md` | Porque é que cada coisa ficou, saiu ou mudou de nome |
| `../pedido.md` | O que o usuário pediu |

## Em que pé está
| Já no jogo | Desenhado, com números | Ideia, em uma página |
|---|---|---|
| 6 famílias de peça, Avançar, Estalar, Cortejo, Estilhaço, árvore da etapa 1; vida, mana, poção e esquiva | **Fechado para a B1b:** tiro do Cajado, Guarda, linhas, raridades, ficha. **Fechado para a etapa 2:** lendários, Gravar, Sopro, Vela, Apagar, Tenebrário, Ofício de trevas. Todo o Necromante; o Cavaleiro da Morte; estados, crítico, Ultimates | Bruxa das Águas, Bruxa do Fogo, Clérigo Sombrio, Caçador Sombrio |

Cada item traz `estado` (no_jogo, desenhado, ideia) e `leva` (que etapa é cada uma: `../builds.md`, 6.1).

## Ferramentas
- `python3 livro/conferir.py`: acusa erro nos catálogos e nos capítulos. Só se entrega sem erro.
- `python3 livro/tabelas.py`: refaz as tabelas dos capítulos a partir dos catálogos.
- `python3 livro/simular.py`: dano de cada build e a procura do que quebra. Com `--grava`, escreve em `combate.md`. Com `--etapa2`, só com o que a etapa 2 tem (demora uns 15 minutos).
- `python3 livro/economia.py`: conta o ouro e o Ferro de uma jornada e acusa o que sair da meta. Com `--grava`, escreve em `ouro-e-mosteiro.md` e `lendarios-e-ultimate.md`.

**Classe nova:** uma pasta nova em `dados/`, com o molde de `classes.md`. Nada do que é das outras muda.

## O que saiu, para não haver dois sistemas com o mesmo papel
| Saiu | Porque | Onde foi parar |
|---|---|---|
| Pares de elemento | Bônus por vestir igual | Cera derretida e geada, em poderes |
| Os 9 conjuntos e a quarta joia | Dois sistemas de conjunto | Só as três peças da mesma armadura |
| Níveis 1 a 6 com seis visuais | Troca de cor não é peça nova | Poder 10 a 60; um visual e um nome por peça |
| Uma barra só para vida e custo | Não pode ser saúde e munição | Vida e mana |
| Dízimo, curar com o corpo, aquecer no marco | Cura de graça | Poção, e Roubo de vida |
| Variação dobrada, cartões de atributo, lacaios de empréstimo, bônus por passar do limite | Regra escondida ou enchimento | Nada; a Carta sem Resposta guarda a ideia da variação dobrada |
| Golpe forte contado | Era crítico com outro nome | Limiares de atributo, agora de crítico |
| Matraca | O usuário não a quis | Os lacaios que batem à ordem, no Grimório |
| Raspadeira | Fora das quatro armas da classe | Abrir a guarda e apagar, na Varinha |
| Vara de barca, Rede de mão, Besta do Cavaleiro | Fora das quatro armas de cada classe | Orbe da cheia, Chicote de água; a Besta é do Clérigo |
| Essência no golpe | A arma de elemento já faz isso | Arma |
| Estado "preso" | Era atordoamento com outro nome | Atordoamento e Congelamento |
| Abrir a guarda por lentidão | Travar e abrir são dois papéis | Vulnerável tem dono próprio |

<!-- GLOSSARIO -->
## Nomes
**Classes (2026-12-25).** Os ids nos dados ficam os de antes.
| Na tela | Quem é | Antes | id |
|---|---|---|---|
| **Necromante** | Venâncio Cardo | Igual | `necromante` |
| **Cavaleiro da Morte** | Mem Cerdeira | Capitão sem Paga | `capitao` |
| **Bruxa das Águas** | Ouroana Barbeita | Barqueira | `barqueira` |
| **Bruxa do Fogo** | Brites Louredo | Defumadora | `defumadora` |
| **Clérigo Sombrio** | Paio Soutelo | Dizimeiro | `dizimeiro` |
| **Caçador Sombrio** | Nuno Teixedo | Nova | `cacador` |

**O resto.** Um nome por coisa. À direita, como estava em `resistencia.md`, `eventos.md` e no `builds.md` antigo.
| Na tela | É | Antes |
|---|---|---|
| **Especialização** | A regra grande que escolhe o jeito de jogar | Caminho; antes, Voto. Nos ids, `voto_` e `caminho` |
| **Variação** | Uma das 3 formas de uma habilidade | Letra |
| **Vida; Mana** | A saúde; o que paga as habilidades | Calor, que era os dois |
| **Poder** | O número da peça, de 10 a 60 | Nível 1 a 6 |
| **Poder lendário** | O efeito especial de uma peça Lendária | Poder; antes, Glosa |
| **Essência de frio, fogo, raio, podridão** | O lendário que troca o elemento de uma habilidade | Rubrica |
| **Peça de ataque, de defesa** | Onde o lendário vai | Gume, pano (ficam nos ids) |
| **Ultimate** | A habilidade grande, de recarga longa | Suprema |
| **Comum, Mágico, Raro, Lendário** | As raridades | Simples, Marcado, Lavrado, Relíquia |
| **Ferreiro; Ouro; Ferro** | Onde se melhora, e com quê | Scriptorium; tinta |
| **Melhorar; Trocar linha; Gravar; Desmanchar** | O que o Ferreiro faz | Iluminar e passar a limpo; emendar; inscrever; raspar |
| **Livro de poderes** | Onde ficam os lendários | Livro das Margens |
| **Santuário** | Volta, viagem, poções, exército | Marco, ossário |
| **Terra dos mortos** | Chão onde o lacaio se ergue depressa | Chão frio |
| **Escudo** | Vida a mais | Brasa |
| **Bênção** | O prêmio de um evento | Gume |
| **Drenar; Último alento; Paga dos mortos; Copo cheio** | Habilidade, passivas e lendário | Tirar o calor; Último calor; Dízimo maior; Calor emprestado (ids iguais) |
| **Tormento; Masmorra de Pesadelo; Nível de mestre** | O depois de zerar | Inverno; Vigília; Necrológio |
| **Maré dos mortos; Dominar a praça; Expulsar** | Mundo e guerra | Transbordo; Dobre; arrancar os nomes, que saiu com a guerra em 27/12 |
| **Vaga; Ataque; Descanso** | O ritmo da resistência | Leva; trama; trégua |
| **Vulnerável** | Leva mais dano | Descoberto |
| **Lentidão, Congelamento** | Devagar; parado | Gelado |
| **Queimadura**, **Veneno** | Os estados de fogo e de podridão | Em chamas, Mofo |
| **Crítico** | O golpe que fere mais | Golpe cheio, Palavra cheia |
| **Fúria, Mana, Fé, Energia** | O recurso das outras cinco; a Bruxa do Fogo usa Mana, como o Necromante e a Bruxa das Águas | Compasso, Rio, Fumo e depois Brasa, Assento, Ferros. O assento e os ferros ficam, como marca e como coisa no chão |
| **Maré,** cheia e vazante | O que vira a mana da Bruxa das Águas | Rio |
| **Fuligem** | O estado da nuvem da Bruxa do Fogo | Veneno, nela |
| **Cajado da Campainha, Duas Penas, Báculo do Abade, Lanterna dos Mortos, Voz do Abismo** | Cinco cajados | Báculo, nos níveis 1, 3, 4, 5 e 6 |
| **Pá de Coveiro, Tenebrário de Finados, Varinha de Osso, Livro Proibido, Foice de Guerra** | Armas | Pá de cova, Castiçal de trevas, Varinha de osso, Grimório dos mortos, Gadanha (o id fica `gadanha`) |
| **Candeia de finados, Arreio de cova** | Peças | Candeia de adro, Arreio de caixão |
| **Meia-lua de São João, Coifa dos Quarenta e Um Pontos, Cilício do Avesso, Joelheiras de Quem Enterrou** | Peças únicas | Meia-lua de São Miguel, Coifa dos Quarenta e Um Nós, Cilício de Crina Preta, Joelheiras do Coveiro Velho |
| **Força, Inteligência, Comando, Vitalidade** | Os atributos | Punho, Saber, Voz, Fôlego; depois Vigor. Os ids `saber` e `vigor` ficam |
| **Limite de lacaios** | Quantos ficam de pé | Contas |
