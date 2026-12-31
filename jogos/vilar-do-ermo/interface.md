# Interface: mapa das telas

Roupa única: ferro forjado com nervura de latão, pedra de cripta, couro costurado e lacre de cera (`interface/nova/` tem o desenho e os renders). No jogo ela mora em
`projeto/interface/estilo.gd` (cores, letras, molduras, estados do botão) e em `folhas.gd` (as peças desenhadas).
Tela nova usa `Estilo.moldura`, `Estilo.vestir`, `Estilo.nome` e `Estilo.rotulo`; não inventa cor nem caixa.

## Caminho

```
Início ── Continuar ─ LUTA ── livro ──┬─ Herói ── Atributos
   │                  │              ├─ Habilidades ── ramo ── Usar ponto, Provar, Tirar
   │                  │              ├─ Mapa ── Viajar, Ir até lá, Só marcar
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
| **Habilidades** | A árvore inteira: 13 habilidades nos galhos, a seiva verde no que ele tem, a raiz com as Especializações. À direita, três sugestões para o ponto, a barra dele e o lacre. Tocar numa habilidade abre o ramo dela: os graus no galho do meio, as escolhas à volta, a leitura ao lado | Com pressa, dois toques gastam o ponto. Com calma, vê-se num ramo só tudo o que muda aquela habilidade. Com ponto por gastar e nenhuma peça nova, o livro abre aqui |
| **Mapa** | O pergaminho do vale na mesa da cripta: lacre vermelho na fortaleza por vencer, preto com vela na que é dele, prego no lugar por fazer, prego em cera preta no feito, anel a arder na Maré. À direita: perigo em crânios, prêmio, por onde se chega e quantos metros. O fio de lã mostra o caminho. Abertas as Ondas, a Ermida leva o anel com o lume e o degrau, e o lacre passa a Jogar | Escolher para onde ir. Para uma fortaleza por vencer, "Viajar" leva ao ponto dele mais perto e deixa o caminho marcado; se a pé for igual, "Ir até lá" |
| **Missões** | Na mesma mesa, até 3 folhas: a terra a vencer, o evento que corre, os lugares mais perto por fazer. A mesma marca do mapa em cada uma; a tocada lê-se à direita | Responde "o que faço agora". A das Ondas diz o degrau e o recorde; a do Tormento, quantos degraus faltam para o próximo. Só entra o que o jogo já tem |
| **Ondas: entrada** | Na mesa das Missões, a primeira folha escolhe o degrau, com um anel para descer e outro para subir, e diz quanto cresce a vida e o dano deles; as outras duas, o que se vai jogar. Ao lado o recorde, o que vencer abre, em quanto tempo o chefe tem de cair para abrir mais, e o que custa cair | Abre no degrau mais alto que ele tem: quem não quer escolher toca em Jogar |
| **Tormentos** | Na mesa das Missões, uma folha por Tormento: o perigo em tinta vermelha, as peças em preta; o fechado tem cadeado e diz que degrau falta vencer. Ao lado, até onde o Ferreiro melhora, o que ele dá e um só lacre: Ligar, Desligar ou Trancado | Abre-se da entrada das Ondas, de Missões e do aviso, e volta para lá. O que muda lê-se numa linha, sempre tirada dos números |
| **Ondas: oferta** | Uma folha por oferta: o sinal no anel de ferro, o ganho em tinta verde, o perigo em tinta vermelha; ao lado, as que já valem | Compara-se sem abrir nada. O dedo que ainda lutava não escolhe: meio segundo de guarda, e tocar só marca |
| **Ondas: baús** | Quatro baús pintados, com o preço em Almas; o que não se paga fica na sombra, o aberto mostra o que tinha | O que falta e o que dá lê-se antes de pagar; o Lendário de quem caiu tem cadeado e diz porquê. Ao lado de Acabar está Outra vez, que para quem venceu é o degrau mais alto que abriu; a coluna diz quantos e em quanto tempo caiu o chefe |
| **Ondas: luta** | A lança do chefe cheia de tempo, as Almas e as ofertas por baixo. O lume sai de quem caiu e o número sobe quando ele chega | Uma barra só no alto. Com o chefe em cena a lança passa a ser dele |
| **Ferreiro, mercadora, baú** | Uma loja-molde: quem atende, os montes, a peça com antes e depois, o preço e o lacre | Comprar e melhorar sem fazer contas. O que falta para pagar lê-se no próprio lacre |
| **Prêmio** | Três cartões com a peça, o poder, as linhas e se serve à barra dele | Tocar marca, o lacre confirma: ninguém escolhe sem querer |
| **Peça no chão** | Foto e luz: comum nada, mágica feixe baixo, rara feixe alto, lendária coluna de miolo branco e aro. Nome só de rara e lendária, a até 6 m | Ver de longe se vale a pena. A altura do feixe diz a raridade sem cor |
| **Início** | Três heróis, já no último jogado; dificuldade no lugar livre | Um toque e continua. Apagar pede certeza e oferece o código antes |
| **Opções** | Dificuldade (com as Ondas abertas, ao lado, os Tormentos abertos e o próximo trancado), som, tremor, lado e tamanho dos botões, poção sozinha, letra | Abre de qualquer página e volta à mesma |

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

## A árvore

- `lugares_da_arvore.gd`: onde fica cada habilidade na pintura e cada escolha no ramo. Habilidade nova: um galho em
  `interface/nova/motor/nos_do_jogo.json`, voltar a fotografar (`motor/arvore.py`, `levar_arvore.py`) e pôr o lugar aqui.
- `galhos_da_arvore.gd`: a casca e a seiva num só desenho; uma imagem pequena diz de que galho é cada ponto. Verde é dele, laranja é o que o toque ia abrir.
- `sugestoes.gd`: as três sugestões. Contam o que está na barra e o que combina (`produz`, `aproveita`); não contam o que ele usa mais, porque o jogo não o mede.
- `apagar tudo` está ao lado da barra. Quando houver várias builds guardadas, passa para lá.

## Heróis e código

Os três moram no mesmo save (`h1`, `h2`, `h3` em `jogo/guardar.gd`); quem já jogava é o `h1`. O código é o herói e o mundo dele,
comprimidos, com seis letras no fim que conferem se veio inteiro. Nunca escreve por cima de ninguém: só entra em lugar livre.

## Imagens feitas do jogo

- O pergaminho desenha-se das medidas de `mundo.json` e `locais.json` (`interface/nova/fonte/desenho_mapa.py`) e fotografa-se na mesa
  (`motor/mapa.py`, `levar_mapa.py`). Mudou o vale, refaz-se: `folha_do_mapa.gd` põe as marcas pelas mesmas contas.
- `interface/fonte/lado.py` põe desenho e jogo lado a lado em `interface/construido/`.
