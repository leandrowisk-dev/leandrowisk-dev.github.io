# Interface: mapa das telas

Roupa única: ferro forjado com nervura de latão, pedra de cripta, couro costurado e lacre de cera (`interface/nova/` tem o desenho e os renders). No jogo ela mora em
`projeto/interface/estilo.gd` (cores, letras, molduras, estados do botão) e em `folhas.gd` (as peças desenhadas).
Tela nova usa `Estilo.moldura`, `Estilo.vestir`, `Estilo.nome` e `Estilo.rotulo`; não inventa cor nem caixa.

## Caminho

```
Início ── Continuar ─ LUTA ── livro ──┬─ Herói ── Atributos
   │                  │              ├─ Habilidades
   │                  │              ├─ Mapa ── Viajar, Ir até lá
   │                  │              ├─ Missões ── Ir até lá
   │                  │              └─ engrenagem ── Opções ── Tela de início
   │                  ├─ minimapa ─────── Mapa
   │                  └─ Uso, ao pé de alguém ── ferreiro, mercadora, baú
   ├─ Código de cópia, Apagar
   └─ Opções
```

Abrir o Livro para o jogo; fechar volta à luta. Qualquer página fica a 2 toques, qualquer ação a 3.

## O que cada uma mostra, e porquê

| Tela | Mostra | Porquê |
|---|---|---|
| **Luta** | Vida e mana em globos, uma caveira por lacaio entre eles; os toques engastados no báculo dele; espera em número grande, gota com o preço quando falta mana, caveira riscada quando não há corpo no chão, aro aceso na suprema pronta; minimapa, tarefa e livro no canto de cima | Só o que muda o próximo segundo. O canto de cima à esquerda fica livre: é de onde eles vêm |
| **Barra do chefe** | Nome e vida numa lança de ferro, só com ele acordado; por baixo, quando começa a encher, a barra de cambalear | Diz se dá para insistir, e quando ele vai parar |
| **Aros** | Verde no herói, visto por cima de quem o tapa; laranja só em elite e chefe | Na horda, a pergunta é "onde estou" e "quem é perigoso" |
| **Seta do golpe escondido** | Seta vermelha na beira do botão, na direção de quem prepara o golpe | O dedo tapa o canto direito: sem ela o golpe vem de surpresa |
| **Herói** | À esquerda a peça tocada, grande, com a que sai ao lado e agora/com ela em linhas; no meio ele, já com ela no corpo, e as seis peças nos nichos; à direita a bolsa e o lacre. Embaixo, os números: tocar neles mostra todos | Lê-se herói, peça, botão. Tocar de novo na escolhida veste; deixar o dedo tranca; Sucata marca para o Ferreiro |
| **Habilidades** | Grupos à esquerda; a habilidade no centro, passivas nas costelas, variações embaixo; a leitura à direita; a barra e os pontos | Gastar o ponto que o livro anunciou. Com ponto por gastar e nenhuma peça nova, o livro abre aqui |
| **Mapa** | O vale pintado da planta do jogo, medalhões em que se toca, e um cartão: foto, perigo em crânios, o que se ganha | Escolher para onde ir. Um botão só: "Ir até lá", ou "Viajar" onde há vela |
| **Missões** | Até 3: a terra a vencer, o evento que corre, os lugares mais perto por fazer; foto e prêmio com o seu sinal | Responde "o que faço agora". Só entra o que o jogo já tem |
| **Ferreiro, mercadora, baú** | Uma loja-molde: quem atende, os montes, a peça com antes e depois, o preço e o lacre | Comprar e melhorar sem fazer contas. O que falta para pagar lê-se no próprio lacre |
| **Prêmio** | Três cartões com a peça, o poder, as linhas e se serve à barra dele | Tocar marca, o lacre confirma: ninguém escolhe sem querer |
| **Peça no chão** | Foto e luz: comum nada, mágica feixe baixo, rara feixe alto, lendária coluna de miolo branco e aro. Nome só de rara e lendária, a até 6 m | Ver de longe se vale a pena. A altura do feixe diz a raridade sem cor |
| **Início** | Três heróis, já no último jogado; dificuldade no lugar livre | Um toque e continua. Apagar pede certeza e oferece o código antes |
| **Opções** | Dificuldade, som, tremor, lado e tamanho dos botões, poção sozinha, letra | Abre de qualquer página e volta à mesma |

## Regras que valem em todas

- **Tela baixa** (celular deitado, 592): a largura vale sempre 1280, para letra e botão não encolherem. A tarefa toma o
  lugar do nome do lugar, porque só cabe uma linha entre o minimapa e os botões.
- **Em pé**: as abas descem para a segunda linha; na luta, as esferas ficam acima dos polegares.
- **Lacre de cera**: um por tela, sempre embaixo à direita, é a ação dela. Ferro com beira verde: o que está escolhido. Abas são só o nome, com um risco verde na aberta; a engrenagem e o fechar ficam sempre no mesmo canto.
- **Cor nunca sozinha**: raridade também tem 0 a 3 losangos; melhor e pior têm seta; falta de mana tem gota.
- **Letra**: 20 ou mais. IM Fell em nomes, abas e botões; Alegreya Sans em texto e em todo número.
- **Peso**: a folha da luta fica na memória; as das telas soltam-se ao fechar o Livro. As casas da bolsa vão num desenho só:
  juntar (`FolhaDeCelas.juntar`) antes de pôr em cena, senão a página passa de 200 desenhos.

## Letras e licenças

IM Fell Double Pica SC e Alegreya Sans (700 e 800), Google Fonts, SIL OFL 1.1. A IM Fell vai sem algarismos e, como a licença
reserva o nome, o ficheiro chama-se "Relicario Titulo". Os textos estão em `projeto/interface/letras/OFL-*.txt` e vão na página.
As folhas refazem-se com `python3 jogos/vilar-do-ermo/interface/fonte/folhas.py`.

## Trocar a árvore

A tela só conhece `PaginasDaArvore` (`projeto/interface/paginas_da_arvore.gd`): grupos, páginas, e o que rodeia cada habilidade.
A árvore livre entra em `dados/arvore.json` com os tipos `ajuste` e `transformacao` (ao lado de `variacao` e `passiva`);
em `SINAIS` põe-se o desenho de cada nó novo. As builds prontas saíram da tela; ficam nos dados para os roteiros de teste.

## Heróis e código

Os três moram no mesmo save (`h1`, `h2`, `h3` em `jogo/guardar.gd`); quem já jogava é o `h1`. O código é o herói e o mundo dele,
comprimidos, com seis letras no fim que conferem se veio inteiro. Nunca escreve por cima de ninguém: só entra em lugar livre.

## Imagens feitas do jogo

- `interface/fonte/mapa.py` pinta `vale.jpg` da planta que `testes/geografia.tscn` exporta. Mudou o vale, refaz-se.
- `interface/fonte/fotos.py` recorta as fotos dos lugares das fotos do robô.
- `interface/fonte/lado.py` põe desenho e jogo lado a lado em `interface/construido/`.
