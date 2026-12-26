# Diablo 4 por completo, parte 4: a tela, a gente e o tempo

## O que aprendemos em 10 linhas

1. **A tela de luta mostra só o que se usa em um segundo.** Vida, recurso, botões, minimapa, uma missão. O resto mora em livros com abas.
2. **O jogo ensina uma coisa por vez, na hora em que ela serve,** com uma missão curta por sistema. Texto é o último recurso.
3. **O mundo "MMO" do Diablo 4 é pequeno de propósito.** Poucos na estrada, mais na cidade, até 12 no chefe do mundo. Masmorra e história são só suas.
4. **Cada um tem o próprio prêmio e o próprio progresso.** Por isso um estranho nunca atrapalha. É a regra que faz tudo funcionar.
5. **Isso custa servidor sempre ligado.** Para nós: pouco dinheiro com 20 pessoas, algumas centenas de dólares por mês com 200, e uma equipe com 2.000.
6. **Uma expansão traz cinco coisas:** classe, região, história, uma atividade que se repete e um sistema de poder. A reforma da base sai de graça, para todos, no mesmo dia.
7. **O que quebrou a cada expansão foi o número.** Nível máximo 100, depois 60, depois 70. Classe nova forte demais. Vida dos inimigos multiplicada por milhões.
8. **A Blizzard teve de refazer quase tudo o que tirava tempo ou poder do jogador:** a grande nerfada de 2023, o excesso de itens, o sorteio que estragava a peça, o passe em linha reta.
9. **O que os jogadores pediram por anos era conforto:** mapa por cima da tela, filtro de itens, achar grupo, progresso valendo para a conta toda. Chegou de um a três anos tarde.
10. **Para nós, a ordem é:** guardar o progresso fora do celular, arrumar a tela, tirar as travas de "uma classe, uma região", e só então juntar pessoas.

## O que está errado no nosso jogo, por ordem de gravidade

| # | O erro | Prova | A correção | Peso |
|---|---|---|---|---|
| 1 | **O progresso mora só no navegador, num lugar só.** Num jogo "sem fim", perder o herói é perder o jogador. O Safari do iPhone apaga o que um site guardou depois de 7 dias sem visita ([R], textos de 2020 a 2022); mudar o endereço do jogo também perde tudo | `user://mundo.json`; não há exportar, conta nem segundo lugar. "Jogo novo" chama `Guardar.apagar()` e leva o único herói | **Já:** código ou arquivo de cópia nas Opções, e 3 lugares de herói. **Antes de qualquer jogo a dois:** save no servidor | Essencial |
| 2 | **Classe e região parecem dados, mas o jogo só sabe abrir uma de cada.** Uma expansão hoje seria uma reforma | `Classe.atual()` devolve sempre a classe inicial, e o `Hud` nasce com ela. `Regiao.criar("vale_do_ermo")` escrito em `jornada.gd:93`. As outras três regiões têm zero lugares. Abertura, mapa e vitória têm texto do vale no código | Seção 5: o "encaixe de expansão", provado com uma região e uma classe de teste, feias, sem arte | Essencial |
| 3 | **A regra central do jogo não cabe num mundo partilhado.** A cidade tomada muda para sempre e a vila a retoma. Se duas pessoas estão ali, de quem é a cidade? E bolsa, mapa e loja param o mundo | `principal.gd:_parar` pausa a árvore toda; 117 linhas de 14 arquivos leem `.frade`, um herói só | Decidir já: **cidade, cerco e masmorra são privados** (seus e do seu grupo); **estrada, Maré e chefe do mundo são de todos**. Toda tela nova tem de funcionar com o mundo andando | Essencial |
| 4 | **A tela não tem organização: tem peças soltas.** Sem minimapa, sem lista de missões, sem livro com abas. Bolsa e Árvore são dois desenhos diferentes. Até 8 botões na mão direita mais 3 no canto | `hud.gd`, `ficha_do_heroi.gd`, `tela_da_arvore.gd`; fotos `arvore`, `bolsa`, `peso-transbordo` | Seção 1: luta com 11 alvos no máximo, um **Livro** só para o resto, e o minimapa como botão do mapa | Essencial |
| 5 | **Ensina quase só com frases, e com palavras que já decidimos trocar.** São 34 conselhos de texto. A frase cobre a luta, e "Dobre", "quarteirão" e "nomes" não dizem nada a quem chega | `conselhos.gd`; o plano manda "Dominar a praça", e o botão ainda diz "Dobre" | Seção 2: no máximo 6 frases nos primeiros 10 minutos; o resto vira lugar, luz, som e botão que acende | Importante |
| 6 | **Na Maré tudo é verde-água:** o chão, os lacaios, os anéis, os prêmios. O sinal some | Foto `peso-transbordo` | Chão neutro; verde-água só para o que é dele. O Diablo Immortal corrigiu este mesmo erro ([Lut Gholein][di2]) | Importante |
| 7 | **Letra pequena demais.** O mínimo de 20 vira uns 9,5 pontos num celular de 740 de largura | Comentário de `estilo.gd`; o texto do mapa (`mapa.gd`) desce até 19 | Mínimo 24 na leitura (uns 11,5 pontos). O que não couber sai, não encolhe | Importante |
| 8 | **A história se conta em duas frases,** e o vilão, que é a nossa diferença, não se sente | `_abertura` em `principal.gd` | Uma cena curta por cidade tomada e uma escolha com rosto (seção 3) | Importante |
| 9 | **Som pronto, tato e cinema não.** Uma Lendária cai com o mesmo som de uma Comum | `sons_do_jogo.gd:100`: um som só para toda peça | Um som por raridade, ouvido antes de se olhar | Depois |

## Como ler
Game designer, 2026-12-26. **Versão descrita:** 3.3.1 (15/12/2026), temporada 16. Quando algo é de outra época, está dito.

**De onde vem cada fato**
- **Com link** = página oficial da Blizzard, aberta e lida.
- **[R]** = resumo de busca na web; não abri a página. Vale menos.
- **[E]** = já estava em `revisao/diablo4-itens-mundo.md` ou `diablo4-luta.md`.
- **(CG)** = conhecimento geral meu, sem fonte aberta.
- **(conta)**, **(palpite)** = meu; falta medir.
- "Nosso jogo" foi conferido no código e nas fotos do robô em tela de celular (1280 × 592), não num celular de verdade.

---

# 1. A tela

## 1.1 A tela de luta (HUD)
1. **O que é:** o que se vê sem abrir nada.
2. **Como funciona:** barra de ações com 6 habilidades, poção, esquiva, vida e recurso [E]. Minimapa num canto, missão ao lado, bate-papo no outro (CG). A Blizzard testou a barra no canto esquerdo para limpar o centro. No PC voltou ao meio, por teste de uso; quem joga longe da tela prefere o canto, e o console ficou só com ele ([fevereiro de 2020][ui20]).
3. **O que se sente:** lê-se a luta e não a interface. A decisão é "gasto agora?", nunca "onde está o botão?".
4. **Liga-se a:** recebe da luta e das missões; manda para o mapa e para o livro.
5. **No Vilar:** *tem a meio.* Barras, chefe, avisos e pontas de seta existem. Falta minimapa. Na pior luta há perto de 19 coisas na tela (conta, pela foto).
6. **Recomendação:** **adaptar, essencial.** Desenho abaixo.

**Luta, celular deitado** (a organização; o estilo é do Designer de interface)

| Lugar | Fica | Sai de lá |
|---|---|---|
| Alto, esquerda | Vida, mana, nível, lacaios | Nome do lugar: aparece ao entrar e some |
| Alto, centro | **Uma** coisa: chefe, ou evento, ou nada | Conselho e chefe ao mesmo tempo |
| Alto, direita | **Minimapa redondo**, que é o botão do mapa; ao lado, o botão do **Livro**, com um ponto quando há novidade | Os botões Bolsa, Mapa e Pausa |
| Debaixo do minimapa | Uma linha de missão, só para ler | |
| Esquerda | Meia tela para andar | Tudo o mais |
| Direita | Ataque, esquiva, poção, até 4 habilidades, suprema | |
| Embaixo, centro | "Usar", só quando há o quê | |
| **Total de alvos** | **11 no máximo**, com o Usar; 5 no nível 1 | |

**Quem fala no centro, quando dois querem falar:** perigo, chefe, evento, missão, prêmio, conselho. Um por vez. A nossa `voz.gd` já faz a fila; falta deixar o conselho fora da luta.

## 1.2 Tela a tela
Os toques do Diablo 4 em celular não existem; a coluna do meio diz onde a coisa mora lá (CG, salvo link). Os nossos toques foram contados no código, a partir da luta.

| Tela | No Diablo 4: o que está à vista, o que se abre | No Vilar hoje | Alvo nosso | Toques: hoje, alvo |
|---|---|---|---|---|
| **Bolsa e equipamento** | Boneco no meio, peças à volta, grade embaixo, itens do mesmo tamanho para não virar quebra-cabeça ([ui][ui20]). Detalhe só da peça tocada, com a vestida ao lado | Celas de um lado, texto embaixo, herói ao fundo. Boa base: já compara | Boneco no centro da página; peça nova já escolhida | Vestir a nova: 2, 2 |
| **Ficha** | Dois números grandes, ataque e **Resistência total**; as linhas ficam escondidas ([temporada 11][s11b]). No beta de 2023 abria nos materiais; mudaram para os números ([beta][beta]) | Quatro números e 20 linhas juntas | Os quatro; tocar abre as linhas dele | 2, 2 |
| **Habilidades** | Árvore com 3 ramos por habilidade; barra embaixo ([LoH][loh]) | Outra tela, outra moldura, 9 abas | Aba do mesmo Livro. O desenho novo é de `arvore-livre.md` | 2, 2 |
| **Paragon e glifos** | Só depois do nível 70 [E] | Não tem | Nem mostrar a aba antes do nível 30 | – |
| **Missões** | Cor por tipo: história, secundária, prioridade [R]. Uma seguida na tela | Uma linha, sem lista | Aba **Missões**: principal, do lugar, do dia. Tocar segue | não há, 2 |
| **Mapa** | Mundo, região, lugar. Filtro de ícones, viagem, achar grupo | Folha bonita, 4 botões de lugar ao lado. Com 30 lugares não cabe | Ícone no próprio mapa; o painel só do lugar tocado | Viajar: 3, 3 |
| **Coleção** (aparência, montaria, bichos) | Desmanchar guarda o visual [E] | Não tem | Depois. Um visual por peça é decisão do usuário | – |
| **Loja da cidade** | Lista de quem vende, bolsa ao lado; "vender o lixo" num toque | Tem: Aldara, Rui, baú | Manter; mesma moldura do Livro | Falar, agir: 2, 2 |
| **Prêmio** | Cai no chão; escolher é raro, e fica nos Sussurros | Três cartões e "Ficar" | Manter: é bom no celular | 2, 2 |
| **Gente** | Amigos, clã, grupo, achar grupo | Não tem | Aba só quando houver servidor | – |
| **Temporada** | Degraus com tarefas; passe à parte | Não tem | Aba só quando existir | – |
| **Morte** | Uma frase e um botão; volta perto | Volta em menos de 2 s | Dizer **quem** o derrubou e com quê. O Path of Exile 2 mostra um resumo da morte na 1.0 [R] | 0 a 1 |
| **Escolher herói** | Heróis de pé, com nível e estado da campanha ([3.1][ptr31]) | Não há; só "Continuar" | Três lugares com nome, classe, nível e tempo | não há, 1 |
| **Criar herói** | Classe, rosto, modo (normal, hardcore) | Só a dificuldade | Classe e dificuldade. Nada mais | 1, 3 |
| **Opções** | Abas: jogo, som, imagem, controles, acessibilidade | Uma página | Ver 1.5 | 2, 2 |

**O Livro (a nossa resposta a "confuso e sem coerência")**
- **Uma moldura só.** Abas na esquerda, conteúdo no meio, detalhe do que se tocou na direita, **um** botão principal no canto do polegar direito. Fechar sempre no mesmo canto.
- **Abas:** Peças, Herói, Habilidades, Missões, Opções. Coleção, Gente e Temporada nascem depois, **quando existirem**. Aba vazia é promessa quebrada.
- **Regra dos toques:** qualquer tela em 2; qualquer ação em 3; voltar à luta em 1.
- **A cor diz uma coisa só.** Laranja é Lendário ou é botão escolhido? Hoje é os dois (foto da bolsa). Escolhido passa a ter outra marca.
- **Com gente junto, o mundo não para:** a tela precisa de uma faixa fina com a vida, e apanhar fecha o Livro (opção).

*Seis linhas do conjunto.* **1.** Telas para decidir com calma. **2.** Acima. **3.** Prende porque há sempre um ponto a gastar e uma peça a comparar. **4.** Recebe itens, níveis e missões; devolve uma build e um destino. **5.** Tem a meio. **6.** Copiar a estrutura do Diablo 4 (pedido do usuário) e **adaptar** ao polegar. Essencial.

## 1.3 Minimapa, mapa e caminho
1. **O que é:** saber onde estou, o que há perto e por onde ir.
2. **Como funciona:** até 2026 só havia o minimapa no canto. O mapa transparente por cima da tela e o caminho traçado vieram na 3.0, de graça, para todos. Escolhe-se um **ou** outro; regula-se zoom, transparência e cor ([LoH][loh]). Depois consertaram setas que mandavam a pontos impossíveis e puseram um botão que leva à atividade seguinte ([3.0.2][p30]).
3. **O que se sente:** nunca se pergunta "e agora?". Os jogadores pediam o mapa por cima desde antes do lançamento [R].
4. **Liga-se a:** eventos, missões, viagem, gente perto.
5. **No Vilar:** *mapa tem; minimapa não.* A seta e as pontas laterais com metros são boas.
6. **Recomendação:** **copiar o minimapa e o caminho, essencial.** Mapa por cima da tela: não, a tela é pequena. No minimapa entram 5 sinais: destino, evento, elite, lugar por fazer, companheiro.

## 1.4 Avisos
1. **O que é:** tudo o que o jogo diz sem ser pedido.
2. **Como funciona:** o evento nasce como círculo no mapa e no chão [E]; nome da região ao entrar; prêmio com luz e som próprios. Os itens novos de conjunto ganharam som e ícone distintos logo depois da estreia, porque passavam despercebidos ([3.0.2][p30]; o porquê é leitura minha).
3. **O que se sente:** o aviso é um convite, não uma ordem.
4. **Liga-se a:** eventos, missões, itens, grupo.
5. **No Vilar:** *tem a meio.* Um texto grande por vez, com prioridade: melhor que muitos jogos. Mas quase tudo é frase, e a mesma cor laranja serve a conselho e perigo.
6. **Recomendação:** **adaptar, importante.** Perigo = som e chão. Evento = círculo e som. Prêmio = luz e som. Texto = só nome e número.

## 1.5 Opções
1. **O que é:** ajustar o jogo a cada pessoa.
2. **Como funciona:** áudio, imagem, controles, jogo e acessibilidade. O filtro de itens tem 25 regras, e a escolha do mapa fica lá também ([LoH][loh]).
3. **O que se sente:** o jogo é meu.
4. **Liga-se a:** todas as telas; no celular, à bateria.
5. **No Vilar:** *tem:* dificuldade, sons, tremor, lado, tamanho, letra, poção automática. É um bom começo.
6. **Recomendação:** **juntar, importante:** cópia do save; qualidade (bateria); números de dano (todos, só os meus, nenhum); efeitos dos outros mais fracos; vibração onde o aparelho deixa. **Não fazer** o filtro de 25 regras: "desmanchar os comuns" basta até sobrar item.

## 1.6 Acessibilidade
1. **O que é:** jogar vendo, ouvindo ou mexendo menos.
2. **Como funciona:** mais de 50 recursos no lançamento. Leitor de tela próprio, letra em três tamanhos, legendas com cor e fundo, contorno colorido em pessoas e itens, som por raridade, trocar qualquer botão, segurar que vira ligar e desligar, mira que gruda no alvo ([acessibilidade][aces]). Depois vieram menos luz piscando e desligar a aberração de cor ([3.3][p33], [3.0][p30]).
3. **O que se sente:** ninguém fica de fora; e quem não precisa usa também.
4. **Liga-se a:** cor, som, opções.
5. **No Vilar:** *tem a meio.* Raridade por pontos além da cor, letra maior, lado trocado, tremor.
6. **Recomendação:** **adaptar, importante.** Pela ordem: segurar vira ligar/desligar no Ataque; contorno nos inimigos; menos luz piscando; som por raridade. **Leitor de tela:** depois, porque um jogo desenhado numa página da web não se lê sozinho (CG).

---

# 2. Como o jogo ensina
1. **O que é:** aprender jogando.
2. **Como funciona:** ao criar, escolhe-se mais ou menos ajuda [R]. Prólogo curto com bater, poção e a primeira masmorra. Depois, **uma missão curta por sistema**, no nível em que serve: ferreiro no 10, joalheiro no 20, ocultista no 25 [E]. O resto vai em dicas de carregamento, que também erram e foram corrigidas ([3.0.2][p30]).
3. **O que se sente:** nunca parece aula. A tarefa pede a ferramenta, e a ferramenta está ali.
4. **Liga-se a:** nível, missões, cidade.
5. **No Vilar:** *tem a meio.* Uma dica por coisa, uma vez, sem parar o jogo. Os botões chegam por nível: ótimo. Mas são 34 frases.
6. **Recomendação:** **adaptar, essencial.**

**O que o Diablo 4 ensina sem escrever** (leitura minha; as três primeiras têm apoio nos textos de arte e som)

| Quer dizer | Mostra com | Nós |
|---|---|---|
| "Vá por aqui" | Luz no caminho certo, silhueta, chão limpo ([arte][arte22]) | Vela acesa e corvo na entrada certa; resto escuro |
| "Perigo na esquina" | Eco e som abafado ([som][som21]) | Foice que raspa antes de se ver o grupo |
| "Isto quebra" | Objetos com som gostoso ao quebrar ([som][som21]) | Cerca e pote quebram com um golpe na primeira rua |
| "Saia daqui" | Forma no chão que enche | Já temos; manter a forma igual para todos |
| "Isto é raro" | Coluna de luz e som | Som por raridade |
| "Botão novo" | Um inimigo fácil que o pede | O botão acende **e** vem a situação que o pede |

**Trocar frases por situações (palpite, a provar com alguém que nunca jogou)**

| Hoje diz | Passa a mostrar |
|---|---|
| "Segure Atacar" | O botão pulsa até ser segurado; um inimigo só, de costas |
| "Bater enche a mana..." | A mana brilha a cada golpe; cheia, o Estilhaço acende |
| "Golpe no chão: toque em Esquiva" | Primeiro golpe marcado é lento (1,2 s); o tempo desacelera uma vez; só a Esquiva acende |
| "Vida baixa: toque em Poção" | A poção pulsa abaixo de 40% |
| "Quem cai se levanta do seu lado" | Já se vê. Apagar a frase |
| "Só os lacaios derrubam a lenha" | Um lacaio corre até lá e começa sozinho |
| "Vá ao meio da praça e toque em Dobre" | O sino balança, a praça acende, o botão diz **"Tomar a praça"** |
| Arqueira, Forcado, Padeira, Rezadeira | O primeiro de cada tipo aparece **sozinho**, faz o golpe uma vez, e só depois vem em grupo |

**Teste que vale:** uma pessoa que nunca viu o jogo joga 10 minutos sem ouvir nada de nós. Passa se tomou o Casal, bebeu, esquivou e vestiu uma peça.

---

# 3. O que se vê e se ouve

## 3.1 Luz e cor
1. **O que é:** escuro que dá medo e em que ainda se enxerga.
2. **Como funciona:** três ideias: *velhos mestres* (detalhe controlado, poucas cores), *volta à escuridão* e *parecer verdadeiro, não ser igual ao real*. Põem ou tiram detalhe para a luta se ler. Cada região tem a sua paleta: serra fria e com névoa, estepe quente e enferrujada, cidade em tons de terra que contrasta com a neve ([arte][arte22]).
3. **O que se sente:** cada lugar tem um clima que se lembra. A chama chama.
4. **Liga-se a:** ensino, avisos, regiões. Cor nova é metade de uma expansão.
5. **No Vilar:** *tem a meio.* As fotos mostram chão cinza e castanho, lisos, com herói cinza em cima. A névoa verde é forte, mas tudo é da mesma cor.
6. **Recomendação:** **copiar as três ideias, importante.** Uma tabela fixa: verde-água só para o que é dele; laranja quente só para gente viva e fogo; vermelho só para perigo; dourado só para prêmio. **Uma paleta por região**, decidida antes do modelo.

**O que falhou lá:** com muitos efeitos, jogadores dizem não saber de quem é o fogo no chão, e a queixa segue em 2026 com o Bruxo [R]. Na 3.3 baixaram efeitos de sigilo para os **outros** jogadores ([3.3][p33]). **Regra nossa:** o golpe deles fica sempre por cima do nosso efeito; o efeito dos companheiros sai a 40% (palpite).

## 3.2 Som
1. **O que é:** ouvir o perigo antes de ver.
2. **Como funciona:** quase tudo tem som, mas há limite de cópias ao mesmo tempo e um **sistema de importância**, que deixa o monstro que interessa furar a mistura. Cada som tem variações. O mundo aberto muda o tempo todo; a masmorra é mais calada para não tapar a luta ([som][som21]).
3. **O que se sente:** peso. A própria equipe lembra que, sem som, a luta fica mais difícil de seguir.
4. **Liga-se a:** luta, prêmios, acessibilidade.
5. **No Vilar:** *tem.* 0,08 a 0,2 s entre sons repetidos e folga de 10 dB para o perigo (`som.md`). É a mesma ideia.
6. **Recomendação:** **manter e completar, importante:** 3 a 4 versões do golpe; som por raridade; ambiente por região. Com 40 inimigos, no máximo 6 vozes deles ao mesmo tempo (palpite).

## 3.3 Música
1. **O que é:** o humor do lugar.
2. **Como funciona:** guardaram no jogo as **camadas separadas** de cada música, para ela não cansar em centenas de horas [R]. O oficial de 2021 diz que ainda não falava de música.
3. **O que se sente:** solidão no campo, peso no chefe.
4. **Liga-se a:** região, chefe, história.
5. **No Vilar:** *tem:* calma, luta e chefe, que se misturam. Falta ouvir em celular.
6. **Recomendação:** **adaptar, depois.** Cada região troca só a camada calma. É a forma barata de cada expansão soar a outra terra.

## 3.4 Narrativa e tom
1. **O que é:** por que lutar.
2. **Como funciona:** campanha de cerca de 35 horas, disse o diretor em 2023; quem corre leva de 13 a 30 [R]. Trocaram o retrato com texto do Diablo 3 por conversas com câmera, e guardam a cena filmada para poucos momentos. As fortalezas se contam **pelo cenário**, sem missão que mande ir ([junho de 2020][jun20]). Quem termina uma vez pode saltar ([LoH][loh]).
3. **O que se sente:** gravidade. Elogio repetido: clima e vilões. Queixa repetida: a primeira expansão acabou num gancho sem fim; a segunda fechou a história e foi melhor recebida [R].
4. **Liga-se a:** região nova, chefe, tutorial, expansão.
5. **No Vilar:** *no papel.* A história de Venâncio é boa e está nas fichas. No jogo há duas frases na abertura.
6. **Recomendação:** **adaptar, importante.** Nada de campanha filmada. Cada cidade: **uma cena de 10 a 15 s** que se pode saltar, no próprio cenário; **uma escolha com rosto** (Tributo ou Expulsar, dita por alguém que tem nome); **três coisas para achar** que contam o lugar. **Regra:** toda expansão fecha o que abriu.

---

# 4. Gente

## 4.1 O mundo partilhado, como é de verdade
1. **O que é:** um mundo aberto com desconhecidos, em doses.
2. **Como funciona:** o servidor abre **cópias** de cada área e põe um número limitado de pessoas em cada uma; quando enche, abre outra. Passa-se de uma a outra sem tela de carregar [R]. A Blizzard diz que isso é filosofia, não limite técnico: ver gente demais faz o jogo deixar de parecer Diablo ([junho de 2020][jun20]).

| Onde | Quantos se veem | Fonte |
|---|---|---|
| Estrada e campo | Um aqui, outro ali. **Número nunca publicado** | [2020][jun20] |
| Cidade | Mais gente, e só depois de certos pontos da história | [2020][jun20] |
| Chefe do mundo | Até **12** por cópia. O diretor disse "de 8 a 12" | [R], da época do beta, 2023 |
| Evento grande | "Uma reunião maior", sem número | [2020][jun20] |
| Masmorra e história | **Só você e o grupo** | [2020][jun20] |
| Grupo | 4 | [E] |
| Clã | 150 | [E] |

| De todos | Só seu |
|---|---|
| Os inimigos do campo e o chefe do mundo | O que cai para você |
| Os eventos | A névoa do mapa e os pontos de viagem |
| A praça da cidade | A história e o estado das fortalezas (uma wiki diz que o mundo depende do progresso de cada um [R]; o detalhe não confirmei) |
| Ver, bater, levantar quem caiu | A dificuldade escolhida: só se cruza com gente da mesma (CG) |

3. **O que se sente:** o mundo está vivo, e continua perigoso. Ajuda-se um estranho sem dizer nada, e cada um segue.
4. **Liga-se a:** recebe eventos, Maré e chefes; dá motivo a aparência, clã e temporada.
5. **No Vilar:** *não tem; a base ajuda.* A regra roda sem tela, o comando do herói já é separado, e o lacaio tem dono (`expansao.md`). Contra: uma pessoa só, pausa, cidade que muda para sempre.
6. **Recomendação:** **adaptar, depois; decidir a forma já (essencial).**

### A forma certa para o nosso
| Espaço | Quem | Quantos | O tempo para? | Por quê |
|---|---|---|---|---|
| **Mosteiro** (praça) | Todos | 12, **sem lacaios de luta** | Não | Ver os outros, trocar, partir juntos |
| **Estrada e campo** | Todos | **4**, contando você | Não | Surpresa sem confusão |
| **Maré e chefe do mundo** | Todos | **8** | Não | O momento de multidão |
| **Cidade a tomar e guerra viva** | Você e o grupo | 1 a 4 | Só sozinho | A conquista é a sua história: ninguém a toma nem a perde por você |
| **Masmorra** | Você e o grupo | 1 a 4 | Só sozinho | Ritmo próprio |

- **Quem ajuda na cidade do outro** ganha experiência, peças e o prêmio da visita. A cidade só passa a ser dele no mundo dele.
- **Lacaios dos outros:** cada companheiro mostra **2**; os demais viram uma luz e os golpes contam. Oito pessoas com 7 cada seriam 56 corpos, mais 40 inimigos: não cabe. A pior luta de hoje, com 8 inimigos e 7 lacaios, já usa 96 dos 150 desenhos.
- **Vida dos inimigos:** no campo não sobe com mais gente; no privado sobe [E]. Copiar.
- **Nunca obrigar.** A Blizzard promete que ninguém é forçado a grupo ([2020][jun20]) e quebrou isso com a Cidadela: era preciso ter outra pessoa, e foi a parte mais criticada da expansão [R].

### O que isso pede de servidor e dinheiro
**Peças que ainda não existem:** conta com recuperação; save no servidor; prêmio sorteado no servidor; quem junta pessoas na mesma cópia; cópia de segurança; aviso de queda; denúncia e bloqueio; alguém que atenda quando cai às 21 h de sábado.

**Contas (estimativas, nada medido):**
- Dados por pessoa: 4 pessoas com 2 lacaios à vista e 40 inimigos são uns 52 corpos × 9 bytes × 12 vezes por segundo, perto de **6 kB/s, 20 MB por hora**. Com folga em dobro, 40 MB por hora.
- Quantos cabem num processador: **não sabemos.** Dois exemplos públicos em Godot, de outras pessoas: 50 robôs usaram 22% de um núcleo, sem multidão de inimigos; outra demonstração, com inimigos e combate, caiu entre 80 e 100 pessoas numa máquina de 2 núcleos [R]. A nossa luta com 40 inimigos é mais pesada. Suponho **15 a 40 pessoas** por máquina de 2 núcleos.
- Preço em São Paulo: máquina de 2 núcleos partilhados e 4 GB perto de **US$ 30 por mês**; com núcleos só nossos, perto de **US$ 60** [R]. Preço muda: em junho de 2026 um servidor europeu popular foi de 16 para 43 euros [R].

| Degrau | O jogador ganha | Precisa | Por mês (conta) | Trabalho de gente |
|---|---|---|---|---|
| **A. Cópia do save** | Não perde o herói | Nada fora do jogo | US$ 0 | Nenhum |
| **B. Conta e save na nuvem** | Mesmo herói em dois aparelhos | Banco de dados pequeno | US$ 0 a 30, **não pesquisado** | Pouco: senha, privacidade |
| **C. Dois a quatro amigos, por código** | Jogar junto | 1 máquina, `wss`, salas | US$ 30 a 60, para 15 a 40 pessoas ao mesmo tempo | Algum: atualizar, vigiar |
| **D. Mundo partilhado, 200 ao mesmo tempo** | Cruzar com gente | 5 a 14 máquinas, banco, vigia, cópias | **US$ 350 a 1.000** | Moderação e plantão |
| **E. 2.000 ao mesmo tempo** | Um MMO | Dez vezes isso, vários lugares | **US$ 3.000 a 9.000** | **Uma equipe.** Custa mais que as máquinas |

*Regra de bolso (CG): "ao mesmo tempo, no pico" costuma ser 5 a 10% de quem joga no dia.*

**Honestidade:** hoje dá para fazer A e B, e C depois da reforma do passo 11 de `expansao.md`. D só com jogadores que já voltam sozinhos. Mundo vazio é pior que não ter mundo: clãs do Immortal pediram fusão de servidores por falta de gente [R]. **Evitar servidores com nome:** um só mundo, com cópias que se enchem.

**Transporte:** WebSocket serve para começar. O iPhone aceita desde o iOS 26.4 um caminho melhor para jogo rápido, o WebTransport [R]; se a Godot o usa na web, não confirmei.

**Lei:** no Brasil, desde 17/3/2026, jogo a que menores possam ter acesso responde pela proteção no bate-papo e pela verificação de idade, e não pode vender caixa sorteada [R]. **Começar sem bate-papo livre:** 8 frases prontas e gestos. Atenção à "peça às cegas" paga com moeda do jogo: um comentário diz que a definição inclui moeda interna [R]. Perguntar a um advogado antes de a pôr.

## 4.2 Grupo e achar grupo
1. **O que é:** jogar com até 3 pessoas.
2. **Como funciona:** 4 no máximo; cada um vê o próprio prêmio; levantar um amigo leva uns 3 s; 10% a mais de experiência [E]. **Achar grupo só chegou em outubro de 2024**, 16 meses depois da estreia, grátis para todos ([lançamento da VoH][voh]). A fila de Planos de Guerra só passou a andar junta para o grupo na 3.1 ([3.1][ptr31]).
3. **O que se sente:** junto é mais divertido, sozinho é possível.
4. **Liga-se a:** eventos, masmorra, chefes, clã.
5. **No Vilar:** *não tem.*
6. **Recomendação:** **copiar a estrutura, depois (degrau C).** Convite por link: na web, basta mandar no WhatsApp, e isto é uma vantagem que o Diablo não tem. Progresso conta para todos desde o primeiro dia.

## 4.3 Clã e bate-papo
1. **O que é:** um grupo grande que dura.
2. **Como funciona:** até 150, grátis [E]; marca no nome, busca por etiquetas, vale entre aparelhos [R]. Não há guerra nem casa de clã (CG). No Immortal há bandos de 8, com incursão de 8 ([beta do Immortal][dibeta]).
3. **O que se sente:** pertencer. No Diablo 4 é fraco, e jogadores dizem que faltam motivos para entrar [R].
4. **Liga-se a:** grupo, chefes, temporada.
5. **No Vilar:** *não tem.*
6. **Recomendação:** **não fazer agora.** Quando for a hora, "Irmandade" de até 30 com uma meta comum por semana, sem punir quem falta. O Immortal tirou tarefas de grupo que obrigavam a esperar os outros ([beta][dibeta]).

## 4.4 Troca
1. **O que é:** dar ou vender peças a outro.
2. **Como funciona:** cara a cara; peça já melhorada e mítica não troca; sem casa de leilões [E]. Em agosto de 2023 a troca foi **suspensa por cerca de um dia** porque duplicavam ouro e itens [R]. Na 3.0.2 proibiram passar pilhas largando no chão ([3.0.2][p30]).
3. **O que se sente:** a peça ruim para mim é boa para ele. O risco é comprar o jogo em vez de jogá-lo.
4. **Liga-se a:** raridade, ouro, segurança.
5. **No Vilar:** *não tem.* Hoje o save mora no aparelho e pode ser editado: qualquer troca nasceria quebrada.
6. **Recomendação:** **depois, e pequena:** só entre quem estava na mesma luta, por 1 hora, uma vez por peça. **Nunca antes** do save no servidor.

## 4.5 Jogador contra jogador
1. **O que é:** zonas de campo onde se pode atacar gente.
2. **Como funciona:** só ali e só quem quer; junta-se uma moeda, purifica-se num altar para a garantir, e quem morre ou sai antes a perde; prêmios de aparência [R]. O dano entre jogadores é cortado em 92% [E]. As fontes discordam de quantas zonas há.
3. **O que se sente:** ganância contra medo: "purifico já ou junto mais?".
4. **Liga-se a:** aparência, builds. Não dá poder.
5. **No Vilar:** *não tem.*
6. **Recomendação:** **não fazer.** Com polegar, navegador e atraso de rede não seria justo. **Aproveitar a ideia** contra o computador: levar as cinzas da Maré até o Santuário, sob perseguição.

## 4.6 Hardcore e jogar só com o que se acha
1. **O que é:** morreu, acabou; ou nunca trocar nem agrupar.
2. **Como funciona:** o hardcore se escolhe ao criar [E]. A dor foi **morrer por queda de conexão**; prometeram um pergaminho que salva sozinho [R; que saiu, não confirmei]. O modo "só com o que se acha" chegou na 3.1, com placar próprio, e volta ao normal no fim da temporada ([3.1][ptr31]).
3. **O que se sente:** cada golpe pesa.
4. **Liga-se a:** temporada, placar.
5. **No Vilar:** *não tem.*
6. **Recomendação:** **depois.** Barato quando houver 3 lugares de herói. Só com esta regra: **aba fechada, ligação ou queda de rede nunca mata**.

## 4.7 Torre e placar
1. **O que é:** quem foi mais fundo.
2. **Como funciona:** chegou em teste no começo de 2026, saiu do teste na temporada 14. Placar por classe e por tamanho de grupo, prêmio semanal só de aparência e um baú; mostra a build de quem está no alto ([3.1][ptr31], [temporada 11][s11b], [LoH][loh]).
3. **O que se sente:** meta para quem já tem tudo.
4. **Liga-se a:** Fosso, builds, temporada.
5. **No Vilar:** *não tem.*
6. **Recomendação:** **adaptar:** já, só o **seu recorde** nas Ondas no adro. Placar público só com servidor, senão é o placar de quem edita o save.

---

# 5. O tempo: temporadas e expansões

## 5.1 Temporadas
1. **O que é:** recomeço marcado, com uma novidade.
2. **Como funciona:** cerca de 4 por ano; herói novo; a novidade tem de aparecer **na primeira hora**; no fim, o herói vai para o reino permanente ([agosto de 2022][ago22]). Hoje há 9 degraus com mais de 100 tarefas, e eles dão pontos de verdade ([LoH][loh]). Em 2025 os degraus tomaram o lugar do renome no reino da temporada ([temporada 11][s11b]). Desde a 3.2 um herói antigo pode **renascer** no nível 1 da temporada, com nome e aparência ([3.2][p32]).
3. **O que se sente:** todos partem juntos. Também cansaço: "outra vez do zero".
4. **Liga-se a:** passe, placar, build nova, expansão.
5. **No Vilar:** *no papel* ("Caderno").
6. **Recomendação:** **adaptar, depois.** O nosso Caderno muda **uma regra do vale**, e entra-se com herói novo **ou** com o de sempre. Um jogador de celular não aceita perder o herói quatro vezes por ano (opinião). O que uma temporada cria de bom fica para sempre.

## 5.2 Passe e loja
1. **O que é:** o dinheiro depois da compra.
2. **Como funciona:** regra pública: **dinheiro não compra poder** ([agosto de 2022][ago22]). Começou com 90 degraus, 27 grátis e 63 pagos, cerca de US$ 10 ([maio de 2023][mai23]). Em abril de 2025 virou **relicários**: escolhe-se a ordem; um grátis, três pagos a 200, 500 e 800, ou 1.000 pelo conjunto ([temporada 8][s8]). A comunidade elogiou escolher e reclamou de receber menos e de a moeda sair da parte paga [R].
3. **O que se sente:** vaidade e coleção; e irritação quando a loja tem o que o jogo não dá.
4. **Liga-se a:** aparência, temporada.
5. **No Vilar:** *não tem*, nem está pedido.
6. **Recomendação:** **não fazer agora.** Se um dia houver: só aparência e expansão; nada sorteado por dinheiro; nada que acabe com data.

## 5.3 As expansões, e como encaixaram
| | **Vessel of Hatred** | **Lord of Hatred** |
|---|---|---|
| Quando | Outubro de 2024 | 27 e 28 de abril de 2026 |
| Classe | 1: Natispírito | 2: Paladino e Bruxo |
| Região | Nahantu | Skovos, com cidade que vira a base do fim de jogo |
| Atividade que se repete | Cidade Inferior; Cidadela para grupo | Planos de Guerra, onda sem fim, pesca |
| Sistema de poder | Runas, mercenários | Talismã com conjuntos, Cubo |
| Nível máximo, **para todos** | 100 caiu para **60**; Paragon até 300 | Sobe para **70** |
| Grátis, no mesmo dia | Dificuldades novas, achar grupo, 2 lugares de herói | Árvore refeita, filtro, mapa por cima, Tormento de 4 para 12 |
| Fontes | [Lançamento][voh] | [Lançamento][loh] |
| O que correu mal | Final em gancho; Cidadela só em grupo; Natispírito muito acima dos outros, por defeitos, até a temporada seguinte [R] | Excesso de sistemas; Planos de Guerra valiam por herói, não pela conta, e isso só mudou em setembro ([3.2][p32]); Paladino enfraquecido logo em maio [R] |
| Preço e junção | – | Perto de US$ 40, **com a primeira incluída** [R] |

**As seis linhas**
1. **O que é:** uma terra nova ligada ao mesmo mundo.
2. **Como encaixa sem partir:** (a) a base muda **para todos**, no mesmo dia, comprem ou não; (b) o novo mora numa **região própria**, com porta no mapa; (c) o item novo usa os mesmos encaixes ou um lugar novo ao lado; (d) a atividade nova entra na **fila comum** das outras; (e) quem não tem joga ao lado de quem tem; (f) pode-se começar por qualquer uma.
3. **O que se sente:** voltar para casa e achar um quarto novo.
4. **Liga-se a:** tudo. Por isso qualquer número mal contido explode aqui.
5. **No Vilar:** *no papel.* Três regiões com nome e nenhum lugar; seis classes no livro e uma no jogo.
6. **Recomendação:** **copiar (a) a (f), essencial.** **Não copiar:** vender parte da árvore. Lá, sem a expansão, só 2 das 3 variantes finais abrem ([LoH][loh]); divide os jogadores dentro da mesma classe.

**Ritmo:** prometeram uma por ano; vieram com 16 e 18 meses de intervalo (conta, pelas datas). Uma equipe enorme não aguentou o ano. **Não prometer data.**

### A lição do nível e do número
- 100, 60, 70: cada mudança mexeu em tudo o que já existia. Em 2024, quem tinha passado do 50 foi **posto no 50** ([lançamento][voh]).
- No Tormento 12 a vida do inimigo comum passa de 11 milhões de vezes a do Normal [E]. Com 12 degraus, dá quase 4 vezes mais por degrau (conta).
- **Regra nossa:** nível **30** é o fim, e fica. Expansão dá **habilidades, poderes e lugares**, não níveis. O crescimento sem fim mora no **Nível de mestre**, com ganho cada vez menor.
- **Teto:** o último **Tormento** nunca passa de **100 vezes** a vida do Normal (palpite; os seis de hoje, em `builds.md`, ficam muito abaixo). As Masmorras sem fundo sobem 6% por degrau e podem passar, porque são recorde e não caminho. Se uma expansão precisar de mais, a peça que quebra é que está errada.

### A forma que o nosso jogo precisa ter HOJE
**Uma expansão nossa =** 1 região + 1 classe **ou** 1 família de inimigos + 1 atividade + 1 regra de poder + uma história que fecha.

| Encaixe | Tem de ser | Hoje | Falta |
|---|---|---|---|
| **Herói** | Vários, cada um com classe | Save já separa heróis e mundos (versão 9) | Tela de escolher, 3 lugares, apagar só um |
| **Classe** | Um arquivo e um corpo | `dados/classes/`: bom | `Classe.atual()` perguntar ao herói; `Hud` refeito por herói |
| **Região** | Um arquivo com lugares, gente, paleta, música, porta e textos | `Regiao.criar(qual)` aceita | Escolher ao viajar; tirar o vale de `jornada.gd`, `principal.gd` e `mapa.gd` |
| **Mapa** | Mundo, depois região | Uma folha | Folha do mundo com portas; ícones em vez de botões |
| **Tomar cidade** | Regra que toda classe consegue | Pede lacaios | Cada classe ganha a praça do seu jeito |
| **Atividade** | Nome, regra, prêmio só dela, entra na fila | `Atividade` serve de base | Uma lista única de "o que fazer agora" |
| **Poder** | Gatilho com nome e números em dados | Motor existe e já é usado pelos lendários | Manter: nunca `if` com nome de peça |
| **O que saiu** | Save velho nunca quebra | Migração em fila: **ótimo** | Lista de "guardados" à vista do jogador |
| **Peso** | Pacote por região e por classe | 34,4 MB de 50; desenho pronto, não feito | Fazer junto da segunda região |
| **Quem tem o quê** | Lista do que o jogador possui | Não há | Um campo no save desde já, com tudo aberto |

**Prova de que está pronto:** acrescentar uma região de um lugar só e uma classe de cubos, **sem tocar em nenhum arquivo de regra**, e jogar meia hora. Se precisar de código, anota-se onde e conserta-se. Fazer antes de desenhar a segunda região.

---

# 6. O que falhou, o que se elogia

1. **O que é:** três anos de reclamação e conserto.
2. **Como funciona:** mudam, a comunidade reage, remendam em semanas, reformam na expansão seguinte.
3. **O que se sente:** está na terceira coluna.
4. **Liga-se a:** todos os sistemas, sobretudo itens, dificuldade e temporada.
5. **No Vilar:** ainda dá para não repetir; a última coluna diz como.
6. **Recomendação:** copiar o conserto, não o erro. Essencial.

| Quando | O que fizeram | O que o jogador sentiu | Como consertaram | Nós |
|---|---|---|---|---|
| Beta, mar. 2023 | Masmorras com ida e volta | Tédio | Menos retorno; os últimos inimigos vêm até você; evento em 60% delas, antes 10% ([beta][beta]) | Últimos do bairro **vêm** até ele |
| Jul. 2023 | Tiraram força de quase tudo na véspera da temporada | Revolta | Admitiram que tirar poder "é ruim"; mudanças cirúrgicas, notas uma semana antes, sempre com alternativa ([conversa][camp]) | Escrever esta regra no livro |
| 2023 | Inimigo sobe sempre com o jogador | "Nunca fico forte" | Dificuldade escolhida [E] | Já decidido. Conferir que o vale **velho fica fácil** |
| 2023 | Peças demais, linhas demais | Horas separando lixo | Menos peças, mais escolha, maio de 2024 [E] | Com a horda, cair **menos** por pessoa |
| Jan. 2024 | Masmorras de armadilhas e um ajudante fraco | "Passo atrás" [R] | Remendos em semanas | Atividade nova se prova pequena |
| Out. 2024 | Melhor atividade só em grupo | Quem joga só ficou de fora [R] | – | Nada obriga a grupo |
| 2023 a 2025 | Sorteio que estragava a peça | Raiva | Têmpera à escolha [E] | Nunca destruir peça |
| Abr. 2025 | Passe novo | "Menos por mais" [R] | – | Ver 5.2 |
| 2025 | Temporadas curtas em novidade | "Lançar, remendar dois meses, repetir", disse o ex-presidente da Blizzard [R] | Reforma na 11 e na segunda expansão | Menos atividades, mais fundas |
| 2026 | Muitos sistemas ao mesmo tempo | "Inchado", mesmo entre elogios [R] | Fila única de atividades | **Um sistema novo por expansão** |
| Dez. 2026 | Prêmio raro demais e bônus com defeito, temporada 16 | Muitos tópicos negativos no fórum; alguns defendem [R] | Em aberto | Prêmio garantido a cada N tentativas |

**Elogios que se repetem:** clima e arte; o golpe tem peso; prêmio individual; o mapa e o filtro quando chegaram; a segunda expansão, média 83 e 90% de recomendação no OpenCritic [R]. **O padrão:** elogiam quando **ganham escolha**, detestam quando **perdem tempo ou poder**.

---

# 7. Dois vizinhos

## 7.1 Diablo Immortal, no celular
1. **O que é:** o Diablo feito para o polegar, e um MMO de verdade.
2. **Como funciona:** o direcional nasce onde o polegar esquerdo toca; à direita, ataque e habilidades; arrasta-se do botão para mirar [R]. O ataque segurado repete [R]. Os menus são grandes; no PC, a primeira tarefa foi **encolher** retrato, minimapa e botões para se ver a luta ([para PC][dipc]). Há caminho automático [R]. Bandos e incursões de 8 ([beta][dibeta]). "Como conseguir" leva ao lugar certo [E].
3. **O que se sente:** o controle é dos melhores em celular, dizem as críticas; Den of Geek acha que sofre nas lutas difíceis [R]. E a loja estraga: críticos estimaram mais de US$ 100 mil para o máximo, número que nem quem o publicou garante [R].
4. **Liga-se a:** clã e bandos obrigam a agenda; a pedra paga entra no poder.
5. **No Vilar:** mira automática, sem arrastar. Direcional já nasce onde se toca (foto `comeco`).
6. **Recomendação:** **copiar, importante:** (a) arrastar do botão para mirar, soltar para lançar, e toque simples com mira automática; (b) "Como conseguir" em toda peça e poder; (c) andar sozinho até a missão, só na estrada e sem luta; (d) recuperar atraso: quem volta ganha mais experiência até alcançar. **Não copiar:** poder pago, dezenas de moedas, dever diário.

## 7.2 Path of Exile 2, só onde faz melhor
1. **O que é:** o rival, mais difícil e mais fundo. A versão completa saiu em 11/12/2026 e é grátis [R].
2. **Como funciona:** na tabela.
3. **O que se sente:** cada vitória foi merecida; cada morte pede explicação.
4. **Liga-se a:** troca, chefes, árvore (partes 1 e 2).
5. **No Vilar:** a árvore livre já bebe daqui; mercado e resumo da morte não temos.
6. **Recomendação:** **copiar só o resumo da morte**, importante. O resto, depois.

| Faz melhor | Como | Nós |
|---|---|---|
| **Vender sem estar presente** | Põe-se a peça à venda num mercador e ela vende com você fora; quem compra paga uma taxa em ouro [R] | O modelo certo, se um dia houver mercado |
| **Dizer por que morreu** | Resumo do dano recebido [R] | Copiar já: é barato |
| **Chefe como prova** | Muitos, cada um aprende-se; crítico os prefere aos do Diablo 4 [R] | Ver parte 1 |
| **Cara própria** | Mais escuro, lento e perigoso [R] | Nós: exército e vilão |
| **Faz pior** | Mais difícil de começar; o texto cansa [R] | Ficar do lado do Diablo 4 |

*Pausa:* lembro-me de que o Path of Exile 2 deixa pausar sozinho e o Diablo 4 não (CG). Para celular, **a nossa pausa sozinho é uma vantagem**: manter.

---

# 8. O resto dos sistemas desta parte
As mesmas seis linhas, deitadas. A última coluna junta a decisão e o peso.

| Sistema e o que é | Como funciona lá | O que se sente | Liga-se a | No Vilar | Decisão |
|---|---|---|---|---|---|
| **Conta única:** o mesmo herói em qualquer aparelho | Tudo no servidor; vale de PC a console [R] | Segurança | Save, amigos | Não tem | **Adaptar** (degraus A e B). Essencial |
| **Sempre ligado:** sem rede não se joga | Obrigatório. Antes da estreia abriram um fim de semana só para testar os servidores [R] | Raiva quando cai | Mundo partilhado | Joga sem rede depois de abrir | **Não copiar:** sozinho, tem de funcionar sem servidor. Essencial |
| **Roda de gestos:** falar sem escrever | Acenos e atalhos, também para achar grupo [R] | Simpatia com estranhos | Grupo, praça | Não tem | **Copiar** com o degrau C. Depois |
| **Aparência:** vestir uma peça com a cara de outra | Guarda o visual do que se desmancha [E]; a loja vende só visual | Orgulho | Itens, passe | Um visual por peça | **Adaptar:** só entre visuais ganhos. Depois |
| **Builds guardadas:** trocar de jeito num toque | Árvore e peças de uma vez, desde janeiro de 2025 [E] | Coragem de experimentar | Árvore, itens | Refazer é grátis | **Copiar:** 2 lugares, com a árvore livre. Importante |
| **Montaria e bicho** | Cavalo no 4º ato [E]; o bicho apanha materiais (CG) | Ritmo | Mapa, coleção | Peças vêm sozinhas; ele corre na estrada | **Não fazer:** já resolvido |
| **Correio da conta:** prêmios que chegam | Desde a 3.2 ([3.2][p32]) | Nada se perde | Conta, eventos | Não tem | **Copiar** com o degrau B. Depois |
| **Mesmo sofá:** dois na mesma tela | Só console. Cada um abre a sua tela, porque no Diablo 3 um parava o outro ([ui][ui20]) | Companhia | Tela, grupo | Não tem | **Não fazer.** Fica a lição: a tela de um não para o outro |
| **Teste público:** provar antes de mudar | Uma semana, só no PC ([3.1][ptr31]) | Ser ouvido | Temporada | Só pilotos | **Adaptar:** um endereço de teste com save próprio. Importante |
| **Voltar depois de meses** | Saltar a campanha, começar por qualquer expansão ([LoH][loh]) | "Ainda sei jogar" | Temporada, expansão | Só "Continuar" | **Adaptar:** ao voltar, 3 linhas: onde estava, o que tem, para onde ir. Importante |

---

# 9. O que decidir agora
| # | Decisão | Recomendo | Se não decidir |
|---|---|---|---|
| 1 | Onde mora o herói | Cópia por código já; nuvem antes de jogar a dois | Alguém perde tudo |
| 2 | Cidade é sua ou de todos | **Sua.** O campo é de todos | A guerra viva terá de ser refeita |
| 3 | Moldura única | O Livro, com a árvore nova já dentro dele | Mais telas soltas para refazer |
| 4 | Nível máximo | 30, para sempre | O 100, 60, 70 deles |
| 5 | Quando juntar pessoas | Depois da horda, da atividade sem fim e de alguém voltar no dia seguinte | Servidor pago e vazio |

**Ordem que proponho, encaixada no `plano.md`:** horda, **com cópia do save junto** → árvore livre dentro do Livro, com minimapa e lista de missões → atividade sem fim, com recorde próprio → **prova do encaixe de expansão** → segunda região ou segunda classe → conta e nuvem → 2 a 4 amigos → mundo partilhado, só se houver gente.

**Conferir com sim ou não**
1. Apagar os dados do navegador e recuperar o herói pelo código, em menos de um minuto.
2. "Jogo novo" nunca apaga um herói sem o nome dele aparecer na pergunta.
3. Da luta, qualquer tela em 2 toques e qualquer ação em 3.
4. No máximo 11 alvos de toque na luta; 5 no nível 1.
5. Quem nunca jogou toma o Casal em 10 minutos lendo no máximo 6 frases.
6. Em toda luta, numa foto cinza, distinguem-se herói, lacaio e inimigo.
7. A classe de cubos e a região de teste entram sem mexer em regra.
8. Com o Livro aberto, dá para o mundo continuar andando sem defeito.

[ui20]: https://news.blizzard.com/en-us/article/23308274/diablo-iv-quarterly-updatefebruary-2020
[jun20]: https://news.blizzard.com/en-us/article/23463858/diablo-iv-quarterly-updatejune-2020
[som21]: https://news.blizzard.com/en-us/article/23731236/diablo-iv-quarterly-updateoctober-2021
[arte22]: https://news.blizzard.com/en-us/article/23788294/diablo-iv-quarterly-updatemarch-2022
[ago22]: https://news.blizzard.com/en-us/article/23816415/diablo-iv-quarterly-updateaugust-2022
[beta]: https://news.blizzard.com/en-us/article/23938289/diablo-iv-open-beta-retrospective-transforming-feedback-into-change
[mai23]: https://news.blizzard.com/en-us/article/23952500/what-you-can-expect-from-diablo-ivs-post-launch-experiences
[aces]: https://news.blizzard.com/en-us/article/23954932/combatting-demons-with-accessibility-in-diablo-iv
[camp]: https://news.blizzard.com/en-us/article/23985148/catch-up-on-the-season-of-the-malignant-campfire-chat
[voh]: https://news.blizzard.com/en-us/article/24140359/what-you-need-to-know-for-vessel-of-hatreds-launch
[s8]: https://news.blizzard.com/article/24189530
[s11b]: https://news.blizzard.com/en-us/article/24244465/vanquish-the-lesser-evils-in-season-of-divine-intervention
[loh]: https://news.blizzard.com/en-us/article/24267729/prepare-for-the-reckoning-lord-of-hatred-draws-near
[p30]: https://news.blizzard.com/en-us/article/24271857/diablo-iv-patch-notes
[ptr31]: https://news.blizzard.com/en-us/article/24259077/the-3-1-ptr-what-you-need-to-know
[p32]: https://news.blizzard.com/en-gb/article/24295394
[p33]: https://news.blizzard.com/en-us/article/24316980/diablo-iv-patch-notes
[dipc]: https://news.blizzard.com/en-us/article/23797159/making-diablo-immortal-for-pc
[dibeta]: https://news.blizzard.com/en-us/article/23761596/diablo-immortal-closed-beta-learnings
[di2]: https://news.blizzard.com/en-us/article/24304159/made-to-suffer-pain-and-anguish-descend-on-lut-gholein

---

# 10. Lacunas

**Sem fonte, dito para não fingir**
- **Quantas pessoas cabem numa cópia do campo ou da cidade no Diablo 4.** A Blizzard nunca publicou, que eu tenha achado. Só o 12 do chefe do mundo, e é de 2023.
- **Como o servidor deles é feito** e quanto custa.
- **Desenho exato de cada tela em dezembro de 2026.** Não vi o jogo rodar; a coluna "à vista" vem de memória, salvo link.
- Clã por dentro (cargos, funções) e bate-papo: nenhuma página oficial atual.
- Se quem ajuda numa fortaleza a vê limpa depois.
- Se o pergaminho de fuga automático do hardcore saiu mesmo.
- Quantas pessoas acabam a campanha, quantas voltam por temporada, quantas jogam hoje.
- Vibração, legendas da luta e modo para daltônicos em detalhe.
- Temporadas 9, 10, 12 e 13: só notícias soltas. Não as julguei.
- Diablo Immortal: quantos se veem numa área, tempo de sessão, tamanho dos botões. Wikis falam em "dezenas" por área, antes da estreia.
- Path of Exile 2 na 1.0: só resumos de busca.

**Não medido no nosso**
- Celular de verdade: letra, alcance do polegar, calor, bateria.
- Processador do servidor por pessoa, com horda. **É a conta que mais pode mudar os preços daqui.** Mede-se com a `Jornada` sem tela e robôs.
- Se o Safari de hoje apaga mesmo o nosso save. A regra dos 7 dias vem de textos de 2020 a 2022; jogo posto na tela de início teria contagem própria, e há relatos nos dois sentidos [R].
- Custo de conta e nuvem; não pesquisei preço.
- O texto da lei brasileira; li resumos de advogados, não a lei.

**Fontes que se contradizem**
| Assunto | Uma diz | Outra diz | Fico com |
|---|---|---|---|
| Chefe do mundo | "8 a 12" | 12 | Até 12 |
| Estreia da segunda expansão | 27/4 | 28/4 | Os dois: muda com o fuso |
| Zonas de jogador contra jogador | 2 na mesma região | 1 em cada de duas | Em aberto |
| Clã do Immortal | 100 | 150 | Em aberto |
| Saltar a campanha | Basta o prólogo (guia de 2023) | Acabar uma vez com um herói (oficial, 2026) | O oficial |
