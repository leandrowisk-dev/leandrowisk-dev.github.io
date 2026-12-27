# Interface: mapa das telas

Roupa única: **Relicário** (`interface/guia.md` é a medida, `interface/direcao.md` a razão). No jogo ela mora em
`projeto/interface/estilo.gd` (cores, letras, molduras, estados do botão) e em `folhas.gd` (as peças desenhadas).
Tela nova usa `Estilo.moldura`, `Estilo.vestir`, `Estilo.nome` e `Estilo.rotulo`; não inventa cor nem caixa.

## Caminho

```
Início ── Começar ── LUTA ── livro ──┬─ Herói ── Atributos
   │                  │              ├─ Habilidades
   │                  │              ├─ Mapa ── Viajar, Marcar destino
   │                  │              ├─ Missões ── Ir até lá
   │                  │              └─ engrenagem ── Opções ── Tela de início
   │                  ├─ minimapa ─────── Mapa
   │                  └─ Uso, ao pé de alguém ── ferreiro, mercadora, baú
   └─ Opções
```

Abrir o Livro para o jogo; fechar volta à luta. Qualquer página fica a 2 toques, qualquer ação a 3.

## O que cada uma mostra, e porquê

| Tela | Mostra | Porquê |
|---|---|---|
| **Luta** | Vida e mana em esferas, lacaios entre elas; botões com recarga em segundos e gota azul quando falta mana; minimapa com o lugar e a tarefa; livro com a conta do que há para ver | Só o que muda o próximo segundo. Pausa e nomes dos botões saíram: não decidem nada na luta |
| **Barra do chefe** | Nome e vida, só com ele acordado | Diz se dá para insistir |
| **Aros** | Verde no herói, visto por cima de quem o tapa; laranja só em elite e chefe | Na horda, a pergunta é "onde estou" e "quem é perigoso" |
| **Seta do golpe escondido** | Seta vermelha na beira do botão, na direção de quem prepara o golpe | O dedo tapa o canto direito: sem ela o golpe vem de surpresa |
| **Herói** | Boneco com a roupa de agora, as 6 casas, 4 números, a peça tocada ao lado da vestida, a bolsa | Comparar e vestir sem sair da página. Seta verde na casa = melhor do que a vestida |
| **Habilidades** | Árvore, pontos, os 4 botões da luta | Gastar o ponto que o livro anunciou. Com ponto por gastar e nenhuma peça nova, o livro abre aqui |
| **Mapa** | Terras, lugares, onde você está, o que se ganha lá | Escolher para onde ir |
| **Missões** | Até 3: a terra a vencer, o evento que corre, os lugares mais perto por fazer; prêmio primeiro | Responde "o que faço agora". Só entra o que o jogo já tem |
| **Opções** | Dificuldade, som, tremor, lado e tamanho dos botões, poção sozinha, letra | Abre de qualquer página e volta à mesma |

## Regras que valem em todas

- **Tela baixa** (celular deitado, 592): a largura vale sempre 1280, para letra e botão não encolherem. A tarefa toma o
  lugar do nome do lugar, porque só cabe uma linha entre o minimapa e os botões.
- **Em pé**: as abas descem para a segunda linha; na luta, as esferas ficam acima dos polegares.
- **Botão de osso**: um por tela, é a ação dela. Laje verde com osso em cima e embaixo: o que está escolhido.
- **Cor nunca sozinha**: raridade também tem 0 a 3 losangos; melhor e pior têm seta; falta de mana tem gota.
- **Letra**: 20 ou mais. Almendra em nomes, abas e botões; Alegreya Sans em texto e em todo número.
- **Peso**: a folha da luta fica na memória; as das telas soltam-se ao fechar o Livro. As casas da bolsa vão num desenho só:
  juntar (`FolhaDeCelas.juntar`) antes de pôr em cena, senão a página passa de 200 desenhos.

## Letras e licenças

Almendra (Bold) e Alegreya Sans (700 e 800), Google Fonts, SIL OFL 1.1. A Almendra vai sem algarismos e, como a licença
reserva o nome, o ficheiro chama-se "Relicario Titulo". Os textos estão em `projeto/interface/letras/OFL-*.txt` e vão na página.
As folhas refazem-se com `python3 jogos/vilar-do-ermo/interface/fonte/folhas.py`.

## Por vestir

Ferreiro, mercadora e baú (hoje só com cor e letra novas), prêmio, árvore no desenho novo, início com três heróis e queda.
