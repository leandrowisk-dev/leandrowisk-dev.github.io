# Vilar do Ermo: a base para crescer

Estudo do Programador, 2026-12-24. Nada foi alterado no jogo. Linhas citadas pelo commit `cc11477`; † = arquivo da obra dos lugares do campo,
ainda sem commit. **Medido** = lido de arquivo ou medida existente. **Estimado** = conta minha, sem teste.

## Resumo
- Número já cresce por dados. **Presos no código:** classe, botão de habilidade, texto de atributo, defesa de cidade, troca de região. Calabouço não existe.
- **Antes da árvore e dos itens, quatro passos** (seção 5): save que migra, herói e exército com dono, habilidade por espaço e não por nome, uma conta única de atributos.
- **O limite de peso são os personagens, não as regiões.** A página tem 45,6 MB de 50: cabem uns 3 personagens. O Venâncio sozinho ocupa cerca de 24 MB dela.
- **Multiplayer:** dá para fazer 2 jogadores juntos contra o mundo, com um servidor fora do painel. A regra já roda sem tela, o que é meio caminho.
  A maior dificuldade é que a luta inteira supõe um herói só, e a tela não aguenta dois Venâncios de hoje.

## 1. O que cresce por dados e o que está preso
| Mais um | Já vem de dados | Preso no código | Custo hoje |
|---|---|---|---|
| **Classe** | Kits e tempos do modelo (`elenco.json`) | Só há o Venâncio: `frade.gd:17,37,44`, `heroi.gd:60,64`, `palco.gd:99`, `aquecimento.gd:100`. Cidade já não exige lacaio | **Alto:** mexer em cerca de 10 arquivos, modelo novo e uma saída para quem não tem exército |
| **Inimigo**, corpo que já existe | Uma linha em `rpg.json:127`, com `base` e `_vezes` (`campones.gd:134`); peso no sorteio (`rpg.json:183`); aquecimento sozinho | "Pesados" fixos (`bando.gd:11`) | **Baixo** |
| **Inimigo**, jeito novo de lutar | Ordem, chamar pelo nome, varrer, dar a volta, ficar longe | Um arquivo de 771 linhas com 21 estados (`campones.gd:12`) | **Médio**, e cada um encarece o próximo |
| **Habilidade** | Tempos, preço, recarga, graus (`rpg.json:30`) | `match` pelo nome (`frade.gd:242`), função vazia em `palco.gd:180` e a cheia em `luta.gd:132`; botão por nome em `hud.gd:12,62,121`, `caras.gd:9,12`, `controle.gd:6`, `ficha_do_heroi.gd:139` | **Alto:** umas 8 edições. "Levar três de seis" não existe: cada botão é uma habilidade |
| **Atributo de item** | Faixa e raridade (`rpg.json:84`) | Texto e peso em `itens.gd:8,11`: sem o texto, mostrar a peça dá erro; sem o peso, a comparação ignora o atributo | **Baixo** |
| **Poder de item** | Nada | `Heroi.soma` só soma números (`heroi.gd:29`). Não há onde dizer "ao estourar, faça isto" | **Alto** no primeiro, baixo depois |
| **Região** | `Regiao.criar(qual)` já aceita outro nome (`regiao.gd:50`) | O jogo abre sempre a do vale (`jornada.gd:69`) e não há como sair dela; mosteiro fixo (`jornada.gd:6,400`); vitória e textos do vale (`jornada.gd:618`, `principal.gd:175,315`). As três outras (`mundo.json:213`) são esboço: falta a lista de lugares que `regiao.gd:160` lê | **Alto** na primeira, médio depois |
| **Tipo de cidade** | Tamanho, casas, gente, dobre (`mundo.json:43`). Seis traçados prontos (`gerador.gd:52`) | Defesa por nome em `conquista.gd:69-73`, `preparo.gd:11,61`, `noticias.gd:6-9`. Chefes `alcaide` e `corregedor` são pedidos e não existem | **Médio** (sem defesa própria: baixo) |
| **Segunda cidade do mesmo tipo** | O sorteio dá outro desenho | A linha da ponte tem coordenada absoluta do Vilar (`defesas.json:22`): outra vila de ponte sai **sem defesa e sem aviso** (`preparo.gd:22`). `noticias.gd:7` cita o Souto e Pedralva pelo nome | **Médio** |
| **Lugar do campo** | Números e posição (`locais.json`) | Construção em `locais.gd:20`, uma classe e uma linha em `atividades.gd`†, texto em `textos_dos_lugares.gd`† | **Médio**, e é o certo: cada um é um jogo próprio |
| **Calabouço** | Só o desenho (`mundo-vivo.md:70`) | Nenhuma linha | **Alto** no primeiro. Atalho: `Regiao.de_tipo` já monta uma região só com um dicionário (`regiao.gd:62`) |
| **Chefe** | Vida, varrer, par, ordem, chamar gente (`rpg.json`, `conquista.gd:368`) | Fase ou golpe inédito cai no `campones.gd` | **Baixo** com peças prontas; médio com golpe novo |
| **Evento do mundo** | Encontro de estrada: tipo, gente, baú (`mundo.json:164`) | Evento com regra não tem base; `Atividade`† serve (começa, anda, fecha, chama gente) | **Médio** |

Também presos: `FATIA := 2` e nível máximo 9 (`heroi.gd:9,79`), item até nível 3 (`itens.gd:18`).

## 2. Onde o jogo supõe um só jogador
"frade" aparece em 239 linhas de 28 arquivos; 115 são acesso direto a `.frade` (medido, sem testes). As atividades† somam mais 79.

| Suposição | Prova | Com vários |
|---|---|---|
| Um herói na cena | `palco.gd:13,19` | Lista de frades; cada um com o próprio `Heroi` |
| Lacaio sem dono | `lacaio.gd:54,202,264`; ordem e foco únicos em `palco.gd:24,26`; contas = todos os lacaios (`palco.gd:47`) | `dono` no lacaio; ordem, foco e contas por dono |
| "É o frade" decide alvo, dano e medo | `campones.gd:373-405,618,639,666-687,731` | "É um herói?" e "o herói mais perto" |
| Grupo acorda, dorme e some pela distância dele | `bando.gd:128,301,422-430`, `conquista.gd:241,443` | O herói mais perto do posto |
| Uma só calma e uma só morte | `sem_luta` e `_morreu` (`jornada.gd:26,205,805`): ele cai, os corpos somem e os grupos se refazem | Calma do grupo; cair é individual e só refaz quando todos caem |
| Tela para o mundo | Pausa, mapa, bolsa e prêmio passam por `_parar` (`principal.gd:153`); o mapa desliga o 3D (`:225`) | Acompanhado, nada para. A porta é uma só, isso é bom |
| Avisos sem dizer de quem | `eventos.gd:20-28,36-37` (calor, contas, botões, recarga) | Cada tela escuta o seu herói |
| Câmera, som, efeitos, mapa | `principal.gd:114-124`; blocos em volta de um foco (`blocos.gd:23,111`) | Continuam locais. O servidor não precisa deles |
| Save de um herói e um mundo juntos | `jornada.gd:874`, `guardar.gd:10` | Herói de um lado, mundo do outro |
| Um sorteio para luta e peça | `palco.gd:31`, `despojos.gd:30` | Peça sorteada por jogador, no servidor |
| Vagas: 8 inimigos, 18 figuras | `mundo.json:4` | Dois exércitos de 7 já passam do teto |

**O que já ajuda:** o herói recebe só `direcao`, `segurando` e `pedir()` (`frade.gd:4`), que é o que viajaria pela rede. A `Jornada` roda sem cenário
(`jornada.gd:9`), em passo fixo e com sorteio próprio. `Vez` já conta atacantes por alvo.

## 3. Multiplayer realista
### Proposta
| Tema | Escolha | Por quê |
|---|---|---|
| Jogo | 2 juntos contra o mundo, por código de convite. Mundo do anfitrião; o convidado traz o herói | O que Diablo tem de melhor em dupla, sem o resto |
| Jogadores | 2. Tentar 3 ou 4 só depois de medir | Teto de figuras e de desenhos |
| Autoridade | Um processo Godot sem tela roda a `Jornada`; o celular manda comandos e mostra | [A Godot recomenda][mp] o servidor como fonte da verdade e "treat all client input as untrusted" |
| Transporte | WebSocket primeiro. WebRTC se a medida pedir | Ver abaixo |
| Próprio boneco | Anda na hora no celular e corrige com o servidor | Sem isso o direcional parece pesado |
| Separação | Os dois na mesma região e perto; longe demais, puxa | Um só grupo de 8 inimigos em cena |

### Transporte
Na web a Godot só tem HTTP, WebSocket como cliente e WebRTC ([exportar para a web][web]).

| | WebSocket com servidor | WebRTC entre celulares |
|---|---|---|
| Atraso | Usa TCP: um pacote perdido segura os outros. A Godot diz que "it's not good for real-time applications like VoIP and fast-paced games" ([doc][ws]) | Feito para isso, com canal que aceita perda ([doc][rtc]) |
| Fora do jogo | Servidor de jogo sempre ligado | Servidor de encontro (sinalização) e, em redes fechadas, um repassador (TURN) |
| Se o anfitrião atende uma ligação | O jogo segue | Para para os dois: o navegador pausa a aba escondida ([doc][web]) |
| Trapaça | O servidor confere | O anfitrião pode tudo |
| Testar aqui, na nuvem | Sim: dois processos sem tela na mesma máquina | Fora da web pede um plugin nativo ([doc][rtc]) |

Contra inimigos do computador, com golpes que avisam perto de meio segundo antes, WebSocket deve bastar (**estimado**; medir com perda e atraso simulados). As duas
opções usam a mesma interface na Godot, então trocar depois é barato.

### O que viaja (estimado)
| Sentido | Conteúdo | Ritmo | Peso |
|---|---|---|---|
| Celular → servidor | Direção, atacar apertado, pedidos numerados | 15 a 20/s | menos de 1 kB/s |
| Servidor → celular | 26 figuras: número, lugar, giro, ação, vida (uns 9 bytes cada) | 12/s | uns 3 kB/s, perto de 10 MB por hora |
| Servidor → celular | Golpe, queda, peça, cidade tomada | quando acontece, com garantia | pouco |

Não se envia corpo, cenário nem animação: os dois lados têm. Cenário sai da mesma semente.
**Não usar** "todos calculam igual e só trocam botões": decimal e ordem de sorteio diferem entre aparelhos, e uma diferença separa os jogos.

### O que precisa existir fora do jogo
| Peça | Quando | Quem |
|---|---|---|
| Página fora do painel | Antes de qualquer teste real. Trato o painel como sem rede: há um [relato público][csp] de bloqueio em outro tipo de página do Claude. Não testei no nosso nem achei documento oficial | GitHub Pages serve a página, não o servidor |
| Servidor Linux ligado, com endereço seguro (`wss://`) | Primeira partida a dois | Conta e pagamento são do usuário. Preço não pesquisado |
| Salas por código | Primeira partida | No mesmo servidor |
| Contas e save no servidor | Só para troca de peças, placar ou o mesmo herói em dois aparelhos | Traz senha, recuperação e dado pessoal: adiar |

O servidor usa a [exportação dedicada da Godot][ded], sem texturas. Falta medir quantas jornadas cabem num processador.
Serviços de borda, como o Durable Objects da Cloudflare, não rodam Godot: servem para encontro e repasse.

### Trapaça
Entre amigos: o servidor confere distância, recarga e dano, e sorteia as peças. O herói que o convidado traz vem do aparelho dele e **pode ter sido
editado**; aceitar isso enquanto não houver troca nem placar. Se um dia houver, o herói tem de nascer e viver no servidor.

### O que não dá
- Contar com rede dentro do painel atual (ver acima).
- Mundo cheio de desconhecidos, como em Diablo 4: pede servidores, moderação e equipe permanentes.
- Jogador contra jogador justo no celular pelo navegador.
- Dois Venâncios de hoje na tela: cada um usa até 107,7 mil triângulos e 43 desenhos (`encomendas.md:54`), de um teto de 250 mil e 150. **O Venâncio leve vem antes.**

### Preparar agora ou esperar
| Agora, porque sai caro depois | Esperar |
|---|---|
| Save com herói separado do mundo | Contas, salas, servidor |
| `Frade.heroi` e `Lacaio.dono` | Avisos com dono, HUD para dois |
| Código novo pergunta `frade_perto(onde)`, não `frade` | Trocar as 115 referências antigas: é o primeiro passo do multiplayer |
| Comando de um lado, regra do outro (já é assim: não furar) | Número de rede por figura, previsão, correção |
| Peça sorteada só em `Itens` (já é) | Peça por jogador, troca |

## 4. Formato alvo
Um arquivo por região e por classe; o resto fica nas tabelas de hoje. `Dados.tabela("regioes/vale_do_ermo")` já funciona: o nome entra no caminho.

```json
// classes/necromante.json (sai de regras.venancio)
{"nome": "Necromante", "slug": "venancio-cardo", "recurso": "calor", "ataque": {}, "comeca_com": ["avancar"], "arvore": "necromante"}

// habilidade em rpg.json: "efeito" aponta para uma função registrada
"estalar": {"efeito": "estourar_lacaio", "marcas": ["osso", "area"], "cara": "estalar", "recarga_s": 10.0, "por_grau": {}}

// poder de item: quando + faz + números
"dente_do_alcaide": {"nome": "...", "encaixe": "arma", "poder": {"quando": "lacaio_estourou", "faz": "erguer_de_graca", "chance": 0.25}}

// tipo de cidade diz a própria defesa; pontos relativos ao lugar
"vila_de_ponte": {"tracado": "ponte_e_rua", "defesa": "linha", "chefe": "estevao"}

// regioes/serra.json
{"id": "serra", "nome": "...", "tamanho": [460, 320], "elenco": ["cao-de-fila"], "abre_com_conquistas": 2, "marcos": [], "lugares": [], "campo": {}}

// calabouço: uma região pequena, com porta e regras que mudam
"cripta": {"base": "calabouco", "salas": [3, 7], "tracado": "salas", "regras_extras": ["escuro"], "chefe": "sacristao"}
```
**Inimigo** fica como está. **Regra nova sempre é função com nome**; o arquivo só escolhe qual e com que números. Não inventar uma linguagem dentro do JSON.

### Save
Hoje versão diferente é tratada como arquivo estragado: vai para o lado e o jogo recomeça (`guardar.gd:29-31`). **Subir a versão agora apagaria o progresso
do usuário na prática.** Um treino retirado também quebra a conta (`heroi.gd:32`).

```json
{"versao": 3, "heroi": "h1",
 "herois": {"h1": {"classe": "necromante", "nivel": 9, "equipado": {}, "bolsa": []}},
 "mundos": {"h1": {"regiao": "vale_do_ermo", "dificuldade": 0, "regioes": {"vale_do_ermo": {"mundo": {}, "conquistas": {}}}}},
 "conselhos": []}
```
- Uma função por salto (`_de_2_para_3`), em fila, e cópia do arquivo antigo antes de trocar. Save mais novo que o jogo: avisar e **não gravar por cima**.
- Id desconhecido não quebra: peça some para uma lista guardada, ponto gasto volta para a mão.
- Quando a árvore chegar (3 para 4): devolver todos os pontos de graus e treinos, para ele montar de novo.
- Conquistas contam no herói, somando regiões. Hoje `jornada.gd:587` copia as da região: entrar na segunda **tiraria contas**.
- A semente é salva e nunca lida (`jornada.gd:69,874`). Ler, antes de existir mundo com outra semente.

### Regiões e peso
| Parte da página (medido) | MB na página |
|---|---|
| Motor da Godot | 13,5 |
| Dados do jogo | 31,9 |
| Dentro deles: Venâncio, 25 de 32,7 MB antes de comprimir | cerca de 24 |
| Dentro deles: cada outro personagem | cerca de 1,4 |
| Dentro deles: textos, números, texturas e todo o cenário | menos de 2 |

- **Região quase não pesa:** o cenário é desenhado por código. O que se baixa aos pedaços é **elenco**.
- Primeiro o Venâncio leve. No tamanho dos outros, com kits, devolveria uns 15 MB (estimado): espaço para uns 10 personagens sem carregar nada aos pedaços.
- Depois, um pacote por grupo de personagens, com o campo `elenco` da região. A Godot abre pacotes em jogo por
  `load_resource_pack` ([doc][pck]). Sem linhas paralelas na nossa exportação, abrir trava um instante: fazer com a tela escura da viagem.
- Só há função para abrir pacote, não para fechar. Memória se controla em `dados.gd:10`, que hoje **guarda todo modelo para sempre**, e no aquecimento, que
  prepara tudo ao abrir (já 15,5 s até Começar). Os dois passam a olhar o elenco da região.
- Uma região viva por vez. Criar a do vale leva 0,5 s nesta máquina; a maior prevista tem 2,6 vezes a área.
- Fora do painel, sem texto base64, a mesma página cairia de 45,6 para uns 34 MB.

## 5. Ordem de refatoração
Cada passo é um commit, com os 167 testes de hoje e os roteiros passando, e nada muda na tela.

### Mínimo, antes da árvore e dos itens
| # | Passo | Onde | Coberto por |
|---|---|---|---|
| 1 | **Save v3:** fila de migração, herói e mundo separados, cópia do antigo | `guardar.gd`, `to_dict` e `_repor` da Jornada | `salvo_v2_vale_zerado.json` (save real), `teste_jornada`, `teste_coluna`, `salvo.json`. Novos: versão 99 não é apagada, id desconhecido não quebra |
| 2 | **Dono:** `Frade.heroi`, `Lacaio.dono`, `Palco.frade_perto(onde)`. `Jornada.heroi` segue como atalho | `frade`, `lacaio`, `palco`, `luta` | `teste_exercito`, `teste_heroi`, `teste_chamado` |
| 3 | **Habilidade por espaço:** registro de efeitos no lugar do `match`; botões e teclas 1, 2 e 3; a tela pergunta qual está em cada um | `frade`, `controle`, `hud`, `caras`, `ficha_do_heroi` | `habilidades.json`, `teste_aquecimento`, `teste_jornada` |
| 4 | **Conta única:** `Heroi.soma` junta uma lista de fontes (nível, treino, peça); textos, pesos e tetos vão para dados | `heroi`, `itens`, `ficha_do_heroi` | `teste_heroi`, peças em `teste_jornada`, `bolsa.json`. Novo: todo atributo tem texto |

Passos 1 e 2 são independentes; 3 e 4 podem ir junto da primeira tarefa da árvore. Só começar quando a obra dos lugares fechar: ela mexe nos mesmos arquivos.

### Junto das fatias
| # | Passo | Com o quê |
|---|---|---|
| 5 | Marcas nas habilidades e fonte "nó da árvore" na conta; `classes/necromante.json` com os números que a árvore já vai tocar | Árvore |
| 6 | Gatilhos de poder: **só os que `builds.md` usar**, chamados onde o fato acontece (queda, erguer, estourar, colher) | Itens com poder |
| 7 | Trocar de região reaproveitando `_nova_jornada` (`principal.gd:101`): guarda, cria a outra, repõe o herói. Marcos e nomes vindos do arquivo | Pós-jogo; é também a porta do calabouço |
| 8 | Defesa escolhida por campo, pontos relativos, notícia no arquivo do lugar | Segunda região |
| 9 | Comportamento de inimigo fora do `campones.gd`, um arquivo por jeito | Primeiro inimigo que pedir golpe novo |
| 10 | Elenco por região no aquecimento e na memória; depois, pacotes | Quando a página passar de 48 MB |
| 11 | Trocar `frade` por "herói mais perto", avisos com dono, mundo sem pausa; prova com dois heróis no mesmo processo, **sem rede** | Começo do multiplayer |
| 12 | Servidor sem tela e dois robôs pela rede local, com atraso e perda simulados | Depois do 11 |

O 11 vale sozinho: se dois heróis jogam bem no mesmo processo, a rede vira transporte. Se não jogam, a rede não conserta.

## 6. Riscos e o que não recomendo
| Risco | Resposta |
|---|---|
| Subir a versão do save sem migração | Passo 1 antes de tudo |
| Mudar o endereço do jogo perde o save: ele fica no navegador, preso ao endereço | Antes da mudança, um código para levar o save |
| Dentro de moldura, o save depende de o navegador aceitar armazenamento de terceiros ([doc][web]) | Mesmo código serve de cópia |
| ~~Classe sem exército não toma cidade: lenha, dobre e anta pedem lacaio~~ **Resolvido:** fazem-se com o herói sozinho | Decisão do Game designer. Sugiro: toda classe é vilão que **comanda os mortos**, de um jeito diferente |
| Builds multiplicam a medida de dificuldade | `medir_jornada.py` com 3 ou 4 builds fixas, não todas |
| Página estoura com personagem novo | Venâncio leve é a encomenda mais valiosa para região, exército e multiplayer |
| `campones.gd` e `jornada.gd` (771 e 901 linhas) incham | Passos 7 e 9, na hora em que houver uso |

**Não recomendo:** reescrever tudo em componentes; um motor genérico de efeitos antes de existirem 3 poderes; trocar "frade" no jogo inteiro agora; sincronizadores
de rede espalhados desde já; conta e login antes de haver partida a dois; segunda classe antes de a árvore da primeira estar boa.

**Não verificado:** celular de verdade, memória no aparelho, abrir pacote na web, bloqueio de rede no painel, preço de servidor. O site da documentação
da Godot não abre nesta sessão; li o texto-fonte oficial da versão 4.7, nos links abaixo.

[mp]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/networking/high_level_multiplayer.rst
[web]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/export/exporting_for_web.rst
[ws]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/networking/websocket.rst
[rtc]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/networking/webrtc.rst
[ded]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/export/exporting_for_dedicated_servers.rst
[pck]: https://github.com/godotengine/godot-docs/blob/4.7/tutorials/export/exporting_pcks.rst
[csp]: https://github.com/anthropics/claude-code/issues/49182

## Acréscimos à fatia 0 (2026-12-24)
Vêm de `builds.md`; tudo invisível, com os mesmos números de hoje.
- A conta única de atributos já nasce em **sete grupos** (soma dentro, multiplica fora) e com os quatro atributos parados em 10.
- Todo golpe carrega um campo **`elemento`** (vazio = osso), que ainda não muda nada.
- O save 3 reserva lugar para atributos, joias e elementos, e separa **contas ganhas**, **já tomou** e **é dele agora** (`resistencia.md`).
