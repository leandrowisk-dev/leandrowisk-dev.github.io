# Interface: mapa das telas

Roupa única: ferro forjado liso, pedra e carvalho, couro costurado, ouro velho e lacre de cera. O desenho está em `interface/nova/` e, no que serve às seis classes, em
`interface/identidade/`. No jogo ela mora em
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
| **Luta** | Vida e mana em globos, entre eles a peça da classe (no Necromante, uma caveira por lacaio); os toques engastados num ferro liso, com a ponta da classe; espera em número grande, gota com o preço quando falta mana, o sinal da classe riscado quando não há corpo no chão, aro aceso na suprema pronta; minimapa, tarefa e bolsa no canto de cima | Só o que muda o próximo segundo. O canto de cima à esquerda fica livre: é de onde eles vêm |
| **Barra do chefe** | Nome e vida numa lança de ferro, só com ele acordado; por baixo, quando começa a encher, a barra de cambalear | Diz se dá para insistir, e quando ele vai parar |
| **Aros** | No herói, fio de marfim com a luz da classe; visto por cima de quem o tapa; laranja só em elite e chefe | Na horda, a pergunta é "onde estou" e "quem é perigoso" |
| **Seta do golpe escondido** | Seta vermelha na beira do botão, na direção de quem prepara o golpe | O dedo tapa o canto direito: sem ela o golpe vem de surpresa |
| **Herói** | À esquerda a peça tocada, grande, com a que sai ao lado e agora/com ela em linhas; no meio ele, já com ela no corpo, e as seis peças nas prateleiras, debaixo de um arco cujo interior é da classe; à direita a bolsa e o lacre. Embaixo, os números: tocar neles mostra todos | Lê-se herói, peça, botão. Tocar de novo na escolhida veste; deixar o dedo tranca; Sucata marca para o Ferreiro |
| **Habilidades** | A porta ferrada inteira: 13 habilidades nas ferragens, a luz da classe no que ele tem, a soleira com as Especializações. À direita, três sugestões para o ponto, as builds guardadas e o lacre. Tocar numa habilidade abre a ferragem dela: os graus na barra do meio, as escolhas à volta, a leitura ao lado e, por baixo, a barra | Com pressa, dois toques gastam o ponto. Com calma, vê-se num ramo só tudo o que muda aquela habilidade. Com ponto por gastar e nenhuma peça nova, a bolsa abre aqui |
| **Mapa** | O pergaminho do vale na mesa de carvalho: lacre vermelho na fortaleza por vencer, preto com vela na que é dele, prego no lugar por fazer, prego em cera preta no feito, anel a arder na Maré. À direita: perigo em lâminas cruzadas, prêmio, por onde se chega e quantos metros. O fio de lã mostra o caminho. Os nomes vão em cartelas de pergaminho claro, com tinta escura; a legenda fica na madeira, por baixo da folha, nunca por cima do mapa. Abertas as Ondas, a Ermida leva o anel com o lume e o degrau, e o lacre passa a Jogar | Escolher para onde ir. Para uma fortaleza por vencer, "Viajar" leva ao ponto dele mais perto e deixa o caminho marcado; se a pé for igual, "Ir até lá" |
| **Missões** | Na mesma mesa, sempre 3 folhas, uma meta em cada: o que fazer, o que dá, e a barra com quanto falta. A tocada lê-se à direita, com um lacre que leva lá. Antes do vale tomado: a próxima fortaleza, o nível (ou o ponto por usar) e um evento ou lugar. Depois: o próximo degrau, o próximo Tormento (ou o recorde de Brasas) e um poder que falta no Livro | Responde "o que faço agora", e nunca fica vazia. Sem relógio nem prazo. Não diz que habilidade ou arma usar |
| **Ondas: entrada** | Na mesa das Missões, a primeira folha escolhe o degrau, com um anel para descer e outro para subir, e diz quanto cresce a vida e o dano deles; por baixo, a escada dos degraus, com o sinal de cada Tormento no degrau que o abre; as outras duas, o que se vai jogar. Ao lado o recorde, o que vencer abre, em quanto tempo o chefe tem de cair para abrir mais, e o que custa cair | Abre no degrau mais alto que ele tem: quem não quer escolher toca em Jogar |
| **Tormentos** | Na mesa das Missões, uma folha por Tormento, sempre na mesma ordem: o sinal (coroa de espinhos com um, dois ou três golpes), o perigo em tinta vermelha e, à direita, em grande, até onde vai o Poder das peças. O ligado arde e leva a cartela "ligado"; o fechado tem cadeado e mostra na barra quantos degraus faltam. Ao lado, até onde o Ferreiro melhora, o que ele dá e um só lacre: Ligar, Desligar ou Trancado | Abre-se da entrada das Ondas, de Missões e do aviso, e volta para lá. O que muda lê-se numa linha, sempre tirada dos números |
| **Ondas: oferta** | Uma folha por oferta: o sinal no anel de ferro, o ganho em tinta verde, o perigo em tinta vermelha; ao lado, as que já valem | Compara-se sem abrir nada. O dedo que ainda lutava não escolhe: meio segundo de guarda, e tocar só marca |
| **Ondas: baús** | Quatro baús pintados, com o preço em Brasas; o que não se paga fica na sombra, o aberto mostra o que tinha | O que falta e o que dá lê-se antes de pagar; o Lendário de quem caiu tem cadeado e diz porquê. Ao lado de Acabar está Outra vez, que para quem venceu é o degrau mais alto que abriu; a coluna diz quantos e em quanto tempo caiu o chefe |
| **Ondas: luta** | A lança do chefe cheia de tempo, as Brasas e as ofertas por baixo. O lume sai de quem caiu e o número sobe quando ele chega | Uma barra só no alto. Com o chefe em cena a lança passa a ser dele |
| **Ferreiro, mercadora, baú** | Uma loja-molde: quem atende, os montes, a peça com antes e depois, o preço e o lacre | Comprar e melhorar sem fazer contas. O que falta para pagar lê-se no próprio lacre |
| **Prêmio** | Três cartões com a peça, o poder, as linhas e se serve à barra dele | Tocar marca, o lacre confirma: ninguém escolhe sem querer |
| **Peça no chão** | Foto e luz: comum nada, mágica feixe baixo, rara feixe alto, lendária coluna de miolo branco e aro. Nome só de rara e lendária, a até 6 m | Ver de longe se vale a pena. A altura do feixe diz a raridade sem cor |
| **Abrindo o vale** | A porta ferrada, com um ramo por classe a acender na cor dela enquanto carrega | Ainda não se sabe com quem ele joga: nenhum emblema de classe aqui |
| **Início** | Três heróis, já no último jogado. Um lugar livre abre a sala dos pendões: um por classe, com frase, recurso, armas e dificuldade; quem ainda não existe tem cadeado e "Em breve" | Um toque e continua. Apagar pede certeza e oferece o código antes |
| **Opções** | Dificuldade (com as Ondas abertas, ao lado, os Tormentos abertos e o próximo trancado), som, tremor, lado e tamanho dos botões, poção sozinha, letra | Abre de qualquer página e volta à mesma |

## Regras que valem em todas

- **Tela baixa** (celular deitado, 592): a largura vale sempre 1280, para letra e botão não encolherem. A tarefa toma o
  lugar do nome do lugar, porque só cabe uma linha entre o minimapa e os botões.
- **Em pé**: as abas descem para a segunda linha; na luta, as esferas ficam acima dos polegares.
- **Lacre de cera**: um por tela, sempre embaixo à direita, é a ação dela. Ferro com beira de ouro velho: o que está escolhido. Abas são só o nome, com um risco de ouro na aberta; a engrenagem e o fechar ficam sempre no mesmo canto.
- **Cor nunca sozinha**: raridade também tem 0 a 3 losangos; melhor (verde-folha) e pior (rosado) têm seta; falta de mana tem gota.
- **Letra**: 20 ou mais. IM Fell em nomes, abas e botões; Alegreya Sans em texto e em todo número.
- **Peso**: a folha da luta fica na memória; as das telas soltam-se ao fechar o Livro. As casas da bolsa vão num desenho só:
  juntar (`FolhaDeCelas.juntar`) antes de pôr em cena, senão a página passa de 200 desenhos.

## Letras e licenças

IM Fell Double Pica SC e Alegreya Sans (700 e 800), Google Fonts, SIL OFL 1.1. A IM Fell vai sem algarismos e, como a licença
reserva o nome, o ficheiro chama-se "Relicario Titulo". Os textos estão em `projeto/interface/letras/OFL-*.txt` e vão na página.
As folhas refazem-se com `python3 jogos/vilar-do-ermo/interface/fonte/folhas.py`.

## O que é de cada classe

As telas são as mesmas para todas. O que muda mora em três sítios, e nenhum é o código das telas:

- **A ficha** (`dados/classes/<id>.json`, bloco `cara`): luz, luz clara, cor do recurso, frase, armas, nome da casa e da tropa, nomes de quem nasce, conselhos e notícias que são só dela. Lê-se com `Estilo.luz()`, `Estilo.luz_clara()`, `Conselhos.texto()`.
- **As imagens**: `classe_<id>.png` (ponta do ferro, coroa da Suprema, emblema, peças do meio), só a dela em memória; `arco_<id>.png`, o que se vê dentro do arco da página do herói.
- **A peça do meio** (`interface/meio/`): a cena entre os globos, filha de `PecaDoMeio`. Recebe o nicho de 216 x 54, escuta `Eventos` e desenha o que a luta dela pede.

Classe nova: a ficha com `cara`, a folha (`classe()` em `interface/fonte/folhas.py`), o arco (`motor_heroi.py` e `levar_muro.py`), a peça do meio. O pendão já está na sala (`dados/pendoes.json`) e abre sozinho quando a ficha existir.
`testes/classe_de_prova/` tem um Cavaleiro a fingir que prova isto (`teste_classe_de_prova.gd`; abrir `jogo.tscn` mostra o jogo com ele). Não vai na página.

Luz da classe é só do que é dela: caminho comprado, Suprema pronta, aro do herói, seta do minimapa. Escolhido é ouro velho, em todas.

## A porta das habilidades

- `lugares_da_arvore.gd`: onde fica cada habilidade na pintura e cada escolha no ramo. Habilidade nova: uma ferragem em
  `interface/nova/motor/nos_do_jogo.json`, voltar a fotografar (`interface/identidade/fonte/motor_porta.py`, `levar_porta.py`) e pôr o lugar aqui.
- `galhos_da_arvore.gd`: o ferro e a luz num só desenho; uma imagem pequena diz de que ferragem é cada ponto. A cor da classe é dele, laranja é o que o toque ia abrir.
- `sugestoes.gd`: as três sugestões. Contam o que está na barra e o que combina (`produz`, `aproveita`); não contam o que ele usa mais, porque o jogo não o mede.
- `minhas_builds.gd` e `janela_da_build.gd`: as builds guardadas (regra em `jogo/builds.gd`). Um toque noutra troca tudo, só fora da luta; um toque na de agora
  muda o nome, guarda por cima ou apaga. Risco inteiro = está como foi guardada; partido = mudou. "!" = falta uma peça. Começa vazio, cabem 4.
- A peça de uma build leva uma `marca`: segue-a na bolsa, no baú e no Ferreiro. Os botões de vender e desmanchar muitas não a levam; vender uma só pergunta antes.
- `Apagar tudo` está ao pé da porta; em pé, ao lado do lacre.

## Heróis e código

Os três moram no mesmo save (`h1`, `h2`, `h3` em `jogo/guardar.gd`); quem já jogava é o `h1`. O código é o herói e o mundo dele,
comprimidos, com seis letras no fim que conferem se veio inteiro. Nunca escreve por cima de ninguém: só entra em lugar livre.

## Imagens feitas do jogo

- O pergaminho desenha-se das medidas de `mundo.json` e `locais.json` (`interface/nova/fonte/desenho_mapa.py`) e fotografa-se na mesa
  (`motor/mapa.py`, `levar_mapa.py`). Mudou o vale, refaz-se: `folha_do_mapa.gd` põe as marcas pelas mesmas contas.
- `interface/fonte/lado.py` põe desenho e jogo lado a lado em `interface/construido/`.
