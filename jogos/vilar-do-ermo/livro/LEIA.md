# O livro de Vilar do Ermo
Fonte única do que é do jogador: classes, armas, armaduras, joias, atributos, elementos, árvore e combate. Ideia nova entra no capítulo dono do assunto. **Desenho de 2026-12-24; classes e armas refeitas em 2026-12-25, pela decisão do usuário.**

## Como tudo se liga
```
 CLASSE  quem eu sou, e como eu tomo a cidade
   |
 ÁRVORE  como eu cresço e o que escolho ---> HABILIDADE o que eu faço ---> ULTIMATE a hora que muda a luta
   |                                               |
 ATRIBUTO em que eu sou forte                      v
   |                                    ESTADO o que acontece com quem eu acerto <--- ELEMENTO
 ARMA como eu bato -------------------------------^        |
 ARMADURA como eu aguento e me movo                        v
 JOIA o que une a build ----------------------> SINERGIA por que tudo junto vale mais ---> COMBATE a conta
```
**Em três linhas.** Algo meu põe um estado em alguém. Outra coisa minha aproveita esse estado, e o golpe sai crítico. Atributo, peça e joia dizem qual das duas coisas eu faço melhor.

## Quem manda em quê
| Assunto | Capítulo | Catálogo em `dados/` |
|---|---|---|
| Encaixes, raridade, nível, poderes, únicas, Scriptorium | [equipamentos](equipamentos.md) | `<classe>/poderes`, `<classe>/unicos`, `comum/poderes`, `comum/jogo/pecas` |
| As quatro classes de arma de cada classe, o golpe de cada tipo, a mão esquerda, as pegas | [armas](armas.md) | `<classe>/armas`, `comum/pegas`, `comum/elemento_da_arma` |
| Linhas e famílias de armadura | [armaduras](armaduras.md) | `<classe>/armaduras` |
| Anéis, amuleto, selo, conjuntos | [joias](joias.md) | `<classe>/conjuntos`, `comum/jogo/joias` |
| Os quatro atributos | [atributos](atributos.md) | `comum/jogo/atributos` |
| Elementos, os dez estados, quem é fraco a quê | [elementos](elementos.md) | `comum/estados`, `comum/jogo/elementos` |
| Pontos, níveis, Caminhos, habilidades, Ultimates, tela | [arvore](arvore.md) | `<classe>/arvore`, `<classe>/habilidades` |
| Quem produz e quem aproveita | [sinergia](sinergia.md) | campos `produz` e `aproveita` de todos |
| A fórmula, tetos, dano por segundo, builds medidas | [combate](combate.md) | `comum/jogo/combate`, `<classe>/builds` |
| As seis classes, o que falta, o molde de classe nova | [classes](classes.md) | `<classe>/classe`, `comum/metas` |

**Desenhos por fazer:** [conceitos](conceitos.md), o pedido de concept art de cada peça. O usuário aprova antes de qualquer modelo.

Fora do livro, cada um com o seu dono:
| Documento | Manda em |
|---|---|
| `../gdd.md`, `../gdd-fatia-1.md` | O vale que já se joga |
| `../builds.md` | O Inverno, as Vigílias, a ordem de construir, o que se salva |
| `../combate.md` | O que já foi **medido** no jogo. Diário de outro setor |
| `../defesas.md`, `../resistencia.md` | Defesas da cidade; a resistência entre as cidades |
| `../expansao.md`, `../mundo.md`, `../mundo-vivo.md`, `../eventos.md` | Mundo, lugares, gente, eventos |
| `../encomendas.md`, `../tecnica.md`, `../plano-conjunto.md` | Pedidos aos outros setores; motor; plano |
| `../pedido.md` | O que o usuário pediu |

## Em que pé está
| Já no jogo | Desenhado, com números | Ideia, em uma página |
|---|---|---|
| Cajado, 6 famílias de peça, Avançar, Estalar, Cortejo, níveis até 9 | Todo o Necromante; o Cavaleiro da Morte; estados, crítico, Ultimates | Bruxa das Águas, Bruxa do Fogo, Clérigo Sombrio, Caçador Sombrio |

Cada item traz `estado` (no_jogo, desenhado, ideia) e `leva` (a ordem está em `../builds.md`, 6.1).

## Ferramentas
- `python3 livro/conferir.py`: acusa erro nos catálogos e nos capítulos. Só se entrega sem erro.
- `python3 livro/tabelas.py`: refaz as tabelas dos capítulos a partir dos catálogos.
- `python3 livro/simular.py`: dano de cada build e a procura do que quebra. Com `--grava`, escreve em `combate.md`.

**Classe nova:** uma pasta nova em `dados/`, com o molde de `classes.md`. Nada do que é das outras muda.

## O que saiu, para não haver dois sistemas com o mesmo papel
| Saiu | Porque | Onde foi parar |
|---|---|---|
| Pares de elemento | Faziam o mesmo que os conjuntos | Conjuntos; cera derretida e geada em poderes |
| Golpe forte contado | Era crítico com outro nome | Limiares de atributo, agora de crítico |
| Matraca | O usuário não a quis | Os lacaios que batem à ordem, no Grimório |
| Raspadeira | Fora das quatro armas da classe | Abrir a guarda e apagar, na Varinha |
| Vara de barca, Rede de mão, Besta do Cavaleiro | Fora das quatro armas de cada classe | Orbe da maré, Chicote de água; a Besta é do Clérigo |
| Rubrica no golpe | A arma de elemento já faz isso | Arma |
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
| **Caçador Sombrio** | Nuno Carvalhal (proposta) | Nova | `cacador` |

**O resto.** Um nome por coisa. À direita, como estava em `resistencia.md`, `eventos.md` e no `builds.md` antigo.
| Na tela | É | Antes |
|---|---|---|
| **Caminho** | A regra grande que escolhe o jeito de jogar | Voto |
| **Variação** | Uma das 3 formas de uma habilidade | Letra |
| **Poder** | O efeito especial de uma peça | Glosa |
| **Rubrica de frio, fogo, raio, podridão** | O poder que troca o elemento de uma habilidade | Mão morta, Vela de finados, Ferro de trovoada, Terra de peste |
| **Ultimate** | A habilidade grande, de barra | Suprema |
| **Vulnerável** | Leva mais dano | Descoberto |
| **Lentidão, Congelamento** | Devagar; parado | Gelado |
| **Queimadura**, **Veneno** | Os estados de fogo e de podridão | Em chamas, Mofo |
| **Crítico** | O golpe que fere mais | Golpe cheio, Palavra cheia |
| **Assento** | O recurso do Clérigo Sombrio, até 5 por pessoa | Dívida |
| **Rio**, cheia e vazante | O recurso da Bruxa das Águas | Maré |
| **Fuligem** | O estado da nuvem da Bruxa do Fogo | Veneno, nela |
| **Da campainha** | Conjunto de joias | Do sineiro |
| **Foice de guerra, Candeia de finados, Arreio de cova, Relicário** | Peças | Gadanha de feno e de centeio (o id fica `gadanha`), Candeia de adro, Arreio de caixão, Relicário de prata |
| **Meia-lua de São João, Coifa dos Quarenta e Um Pontos, Cilício do Avesso, Joelheiras de Quem Enterrou** | Peças únicas | Meia-lua de São Miguel, Coifa dos Quarenta e Um Nós, Cilício de Crina Preta, Joelheiras do Coveiro Velho |
| **Força, Saber, Comando, Vigor** | Os atributos | Punho, Saber, Voz, Fôlego |
| **Calor** | A vida e o que paga as habilidades, no Necromante | Igual |
| **Conta** | Um lugar de lacaio | Igual |
