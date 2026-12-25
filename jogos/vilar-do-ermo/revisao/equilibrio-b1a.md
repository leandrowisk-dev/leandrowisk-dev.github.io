# Equilíbrio da B1a: ponto da situação

**Números fechados.** No jogo: `dano_deles` 1,5 no Casal e 2,0 de Vilar em diante, `vida_deles` 1, poção a voltar em 30 s. Nenhum golpe tira mais de 45% da vida.

| Quem | Jornadas | Mortes por vale | Poções: Casal, Vilar, Pedralva | Travou |
|---|---|---|---|---|
| Fogueira | 24 | 0,29 | 1,5 / 7,2 / 10,2 | 0 |
| Fila gelada | 12 | 0,25 | 1,5 / 6,2 / 7,2 | 0 |
| Coveiro | 12 | 0,25 | 1,5 / 7,6 / 11,8 | 0 |
| Iniciante | 12 | 0,25 | 2,8 / 9,9 / 13,2 | 0 |

- As mortes ficam na faixa pedida (0,2 a 1,5), na ponta de baixo. Mais de metade das jornadas acaba sem morte: a mediana é 0.
- A Fogueira deu 0,08 nas primeiras 12 (uma morte). Repetida com 24 jornadas, para separar acaso de defeito, deu 0,29. Nada foi mudado nela.
- **As poções não cumprem a meta de 2 a 5 por cidade:** o Casal fica abaixo (menos no iniciante) e Vilar e Pedralva passam. Chegar ao chefe com pelo menos uma poção: sempre.
- Quem joga sem build não foi medido com estes números finais.

## As medidas que levaram até aqui
Piloto, ordem Casal, Vilar, Pedralva, 8 jornadas por linha. Uma morte a mais ou a menos muda 0,12.

| Etapa | Quem | Mortes por vale | Poções: Casal, Vilar, Pedralva |
|---|---|---|---|
| Como veio, poção a 30 s | Sem build | 0,0 | 0,2 / 2,6 / 3,4 |
| | Fogueira | 0,1 | 0,6 / 1,9 / 4,8 |
| | Fila gelada | 0,0 | 0,2 / 2,9 / 3,0 |
| | Coveiro | 0,0 | 0,5 / 2,6 / 5,4 |
| | Iniciante | 0,0 | 0,9 / 4,6 / 5,2 |
| Poção a 40 s | Sem build e iniciante | 0,0 | Igual: a volta por tempo nunca falta |
| Mais menos mana (2/s, 10/s fora da luta) | Sem build e iniciante | 0,0 | 0,8 / 2,4 / 2,6 e 1,9 / 8,0 / 8,6 |
| Poção a 40 s e mais vida deles (0,30 por força) | Sem build e iniciante | 0,0 | 0,2 / 3,9 / 3,2 e 1,0 / 5,0 / 7,4 |
| Poção a 40 s e dano deles no Venâncio ×1,5 | Sem build | 0,0 | 1,1 / 4,2 / 3,2 |
| | Iniciante | 0,2 | 3,0 / 8,4 / 10,1 |
| Poção a 40 s e dano deles no Venâncio ×2 | Sem build | 0,4 | 1,6 / 6,1 / 5,0 |
| | Iniciante | 0,5 | 3,5 / 9,2 / 14,0 |

Poção, mana e vida dos inimigos, pela ordem combinada, não chegaram. O que mexe é o dano deles; o Diretor aprovou.

## O que mudou
- Tetos do livro: 5 de mana por segundo e 15% nas passivas. Pá a 1,75.
- Árvore: refaz-se em qualquer lugar fora da luta.
- Jornadas paradas: na quina de uma casa em Pedralva o caminho mandava ir e voltar sem fim. Era defeito do jogo; corrigido, com teste.
- O piloto larga um evento onde ninguém cai há 45 s.
- As jornadas que passam dos 40 minutos são cidades retomadas pela resistência, não travas.
