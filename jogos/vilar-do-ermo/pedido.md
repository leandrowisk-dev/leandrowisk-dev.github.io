# Vilar do Ermo — Pedido

## Pedido original
> o primeiro projeto vai ser com base nos personagens que estamos desenvolvendo na outra conversa

> O jogador controla o necromante que é o vilão, a tarefa do necromante é conquistar a vila onde os camponeses moram

Escolhas do usuário (2026-12-23): **ação com lacaios** (anda e luta com o Venâncio; quem morre pode
ser erguido como lacaio e luta ao lado dele), avanço **bairro por bairro**, celular **deitado**.

> Eu quero um jogo de rpg de munda aberto ao estilo de diablo porém na perspectiva do vilão no qual ele vai corrompendo o mundo conquistando as cidades, uma dificuldade que vai evoluindo cada vez mais a medida que vai conquistando, vários tipos de cidades tamanhos e densidades.

(2026-12-23, depois de receber o primeiro bairro. **Esta direção vale sobre as escolhas anteriores**:
o avanço deixa de ser bairro por bairro e passa a ser um mundo aberto de cidades.)

> Acho que um agente que tem que ajustar o combate com base nos jogos do estilo, principalmente do diablo.

(2026-12-23. Criado o setor **Combate**, `jogo-combate`.)

> O mundo também não so tem cidade neh tem outros locais para explorar, diversidade, animais um mundo de verdade neh, porém qualquer tipo de personagem, animal, lacaio tem que ser feito no outro estúdio que é próprio pra isso, esse estudio aqui serve pra fazer todo o resto

(2026-12-23. Regra gravada no `CLAUDE.md`. Encomendas em `encomendas.md`.)

## Conceito
RPG de ação em mundo aberto, ao estilo de Diablo, do lado do vilão. Você escolhe um de seis vilões, começando pelo necromante, anda livre pelo mundo, vence cidade por cidade e enfrenta hordas que não acabam, enquanto o mundo reage cada vez mais forte.

## Premissas
- É o mesmo jogo crescendo: luta, lacaios, erguer e colher continuam. Vilar do Ermo é a primeira vila; o nome do jogo segue provisório.
- "Ao estilo de Diablo": vista isométrica, muitos inimigos, níveis, habilidades, itens que caem e se equipam. Nada copiado da marca: nomes, visual e textos são nossos.
- Um jogador por enquanto, com a base pronta para vários (pedido de 2026-12-24). Celular deitado e computador, no navegador.
- Corrupção se vê: terra, céu, casas e gente mudam onde ele conquistou.
- O necromante é o vilão de verdade. Sem sangue.
- Enquanto só há Estêvão e Constança animados, os defensores se repetem com força, tamanho de grupo e comportamento diferentes.

## Fatias
1. Entrada da ponte: feita.
2. **Mundo aberto pequeno (jogável; falta equilíbrio e atividades dos lugares):** uma região para andar livremente, com três povoados de tamanhos e densidades diferentes, conquista, corrupção visível, dificuldade que sobe, nível, habilidades e itens.
3. Mais regiões, tipos de cidade e inimigos, conforme o elenco crescer.

## Plano (Diretor, 2026-12-24)
**Regra do usuário:** o estúdio testa sozinho e segue sozinho; não espera opinião dele entre etapas. Ele joga quando uma versão jogável fica pronta.
**Alvo:** RPG de ação ao estilo de Diablo 4, do lado do vilão. Mecânica do gênero, sem copiar nomes, textos nem visual.

> qual é o seu plano pro jogo? Vai ter gameplay depois de "zerar" terá árvore de habilidades, o itens terão suas próprias estatísticas? Vai dar pra fazer builds combinadas? Quero um jogo ao estilos diablo 4, não se esqueça.

1. Lugares do vale com atividade própria (em construção).
2. **Guerra viva** (`resistencia.md`): a humanidade trama, retoma cidades, reforça e contra-ataca; o jogador impede ou não.
   Depois: árvore de habilidades, itens com estatísticas e poderes próprios, builds que combinam (desenho em `builds.md`).
3. Jogo depois de zerar: níveis de dificuldade do mundo, calabouços que se repetem com regras diferentes, chefes, progressão longa.
4. Eventos, segredos, dia e noite, animais (quando o Estúdio de Personagens entregar).
5. Mais regiões, com novos tipos de cidade e inimigos.

> O jogo tem que ser completo com espaços para futuras expansões, multiplayer, classes, inimigos, habilidades, itens, régioes, inimigos, dungeons e muito mais.

> O que vc acha de uma "resistência" onde os cidadãos se organizao, se armam, vivem e se organizam para retomar os pontos perdidos, fazer dungeons subterrâneas, montanhas, acampamentos com essa resistência

**Resistência:** a força contrária do mundo. Quem foge das cidades se junta, se arma, vive em esconderijos (acampamentos, serra, subterrâneos) e age para retomar o que perdeu. Liga cidades, estrada, lugares e calabouços. Desenho em `resistencia.md`; entra junto do jogo depois de zerar.

**Base para crescer:** classe, inimigo, habilidade, item, região e calabouço entram como dados, sem reescrever o jogo; nada novo pode supor um só jogador ou uma só classe. Estudo e ordem em `expansao.md`. Multiplayer vem depois de o jogo para um estar completo, e precisa de um servidor fora do painel.

Cada etapa só vai ao painel depois de testes, robô, medidas e fotos conferidas pelo Diretor.

## Encomendas ao Estúdio de Personagens
- Versão leve do Venâncio, com kits.
- Animações dos oito camponeses restantes (já estão na fila de lá).

## Log
- 2026-12-23: Diretor: jogo aberto; elenco da fatia: Venâncio, Lacaio, Estêvão e Constança.
- 2026-12-23: Game designer: regras e números da fatia (erguer ou colher cada corpo; até 3 lacaios; 14 camponeses). Diretor aprovou.
- 2026-12-23: Programador: entrada da ponte jogável do começo ao fim, com cenário, telas e sons.
- 2026-12-23: Diretor: conferiu testes e fotos; baixou o dano dos camponeses para quem está começando. Versão no painel, esperando o usuário jogar.
- 2026-12-23: Usuário pediu RPG de mundo aberto ao estilo de Diablo, do lado do vilão. Diretor refez o conceito e as fatias.
- 2026-12-23: Game designer: regras do mundo aberto. Diretor aprovou: três povoados em qualquer ordem, exército obrigatório para conquistar, dificuldade sempre crescente. Construção em duas etapas, cada uma publicada para jogar.
- 2026-12-23: Usuário pediu mundo de verdade, com lugares e animais, e fixou: criatura só no Estúdio de Personagens. Game designer entregou `mundo-vivo.md` (9 paisagens, 17 tipos de lugar, eventos, animais) e `encomendas.md`. Diretor aprovou.
- 2026-12-23: Combate: luta refeita ao estilo do gênero (golpe em arco, segurar repete, 7 lacaios, 3 habilidades, Domingos chefe). Diretor conferiu e aceitou 98% de vitórias do piloto mediano na ponte, por ser o primeiro lugar; o aperto vem das cidades.
- 2026-12-23: Programador: Vale do Ermo andável (3 povoados, 5 paisagens, 7 lugares, mapa, corrupção). Diretor conferiu, juntou com a luta nova e abriu a etapa B: conquistar dentro do mundo.
- 2026-12-24: Programador: etapa B, conquista dentro do mundo aberto (chefes, dobre, níveis, itens no corpo, save, vitória do vale). Diretor rodou os testes, conferiu as fotos e aprovou para o usuário jogar. Pendente: retomada, atividades dos 7 lugares, equilíbrio (folgado para o mediano; só colher ainda toma dois lugares) e teste em celular.
- 2026-12-24: Usuário zerou o vale: "não achei difícil"; travou na primeira vez que inimigos avistam e que solta cada magia; o que mais empolga é conquistar cidades e descobrir quantos são e como se defendem. Diretor abriu: sumir com os engasgos, defesa própria de cada cidade, dificuldade maior.
- 2026-12-24: Game designer: `defesas.md` (corrida no Casal, linha da ponte em Vilar, emboscada em Pedralva, notícias dos mortos, coluna de retomada). Diretor aprovou; construção começa quando os engasgos forem resolvidos.
- 2026-12-24: Programador: engasgos de primeira vez eram sombreadores montados no meio do jogo; agora tudo é preparado numa tela de carregamento (46 → 0 na partida medida). Diretor rodou os testes; falta confirmar no celular do usuário.
- 2026-12-24: Programador: defesas próprias (corrida, linha da ponte, emboscada), notícias dos mortos, preparo por conquista e refugiados. Diretor rodou os testes, conferiu as fotos e aprovou. Aceito por ora: mediano ainda folgado (0,1 a 0,4 morte por vale) e iniciante com 47% no 4º quarteirão se for a Pedralva em segundo; decidir com a opinião do usuário. Próximo: coluna na estrada e cidades que aprendem o jeito dele.
- 2026-12-24: Programador: coluna que marcha pela estrada depois da segunda conquista e cidades que aprendem o jeito dele; emboscada melhor enquadrada na tela em pé. Diretor rodou os testes (160, sem falha) e a exportação e conferiu as fotos do celular. Dificuldade quase igual nas medidas; segue o ponto fraco do iniciante no 4º quarteirão de Pedralva (47%). Decidir com a opinião do usuário. Sem causa achada: um quadro pesado (cerca de 360 desenhos) ao reabrir o jogo no Casal.
- 2026-12-24: Usuário jogou a versão da coluna: "Não engasgou, não sei bem se encontrei esse grupo, morri uma vez na cidade grande, só lá que eu encontrei dificuldade o resto tava fácil." Diretor decidiu: Casal, Vilar e a estrada mais apertados, Pedralva como está; a coluna tem de ser impossível de não notar. Depois, atividades dos 7 lugares.
- 2026-12-24: Combate: Casal, Vilar e estrada mais apertados, folga para quem cai (Diretor aprovou a regra nova) e coluna com recado grande, corno e desvio para cruzar com ele. Diretor rodou os testes (167, sem falha) e a exportação e conferiu as fotos do celular. Aceito por ora: mediano com 0,3 a 0,4 morte por vale (a meta era 1), Casal em primeiro leve de propósito, iniciante com 32 a 36% no 4º quarteirão se começar por Pedralva. Próximo: atividades dos 7 lugares.
- 2026-12-24: Usuário: não quer que o estúdio dependa dele para seguir, e quer o jogo ao estilo de Diablo 4 (árvore, itens com estatísticas, builds, jogo depois de zerar). Diretor escreveu o Plano e abriu o desenho das builds e do pós-jogo.
- 2026-12-24: Usuário: jogo completo, com espaço para expansões, multiplayer, classes, inimigos, habilidades, itens, regiões e dungeons. Diretor pôs no Plano e abriu o estudo da base (`expansao.md`).
- 2026-12-24: Game designer: `builds.md` (árvore de 42 nós, 6 Votos, 18 glosas, Invernos e Vigílias). Diretor aprovou; construção começa pela fatia 0 de `expansao.md`, quando os lugares fecharem.
- 2026-12-24: Usuário liberou pedir itens, lacaios, inimigos, chefes, animais e animações de golpe e habilidade direto ao outro estúdio. Diretor enviou a primeira encomenda: Venâncio leve com 8 gestos novos, lacaios, chefes e inimigos próprios, animais e segunda família de peças. Martim, Maria, Pero, Afonso, Guiomar e Sancha já estão aprovados lá, em versão leve: trazer para o jogo.
- 2026-12-24: Programador: os 7 lugares do vale têm atividade e prêmio próprios. Diretor rodou os testes (207, sem falha) e a exportação (45,8 MB), conferiu as fotos do celular e pôs no painel. Aceito por ora: não muda a dificuldade do mediano; ermida e covas ainda duras para o iniciante. Próximo: Sancha, Martim e Maria na luta, depois a base e a árvore.
- 2026-12-24: Usuário propôs a Resistência (cidadãos que se organizam, vivem em esconderijos e retomam pontos). Diretor adotou como fio do jogo depois de zerar e abriu o desenho.
- 2026-12-24: Game designer: `resistencia.md` (gente que foge, retomada de quarteirão com aviso, três esconderijos com chefe, escolha final). Diretor aprovou, inclusive a troca da regra "marco nunca se perde". Entra em fatias: R1 (acampamento) depois das peças com poderes; o resto junto dos Invernos e Vigílias. Vigiar: ignorar custa pouco na simulação; medir na R1.
- 2026-12-24: Usuário: "Mas a resistência, não precisa necessariamente se reorganizar dentro da cidade, pode ser também em outras localidades fora das cidades". Diretor: o normal passa a ser fora da cidade, com várias localidades; as adegas viram caso especial.
- 2026-12-24: Usuário: "Mas não precisa ser os mesmo, exemplo eu tomei uma cidade, um tempos depois um grupo de camponeses vão se organizar e tramando retomar a cidade, fica a meu criterio ir ou não impedir se eu não impedir a cidade e retomada pelos camponeses, eles reforçam a cidade e se prepaeam pra se defender e ou retomar outra cidade, a humanidade tenta sobreviver e contra atacar". Diretor: guerra viva desde a primeira conquista, com cidade que cai de verdade; entra depois da base (fatia 0) e antes da árvore.
- 2026-12-24: Game designer: `resistencia.md` refeito como guerra viva. Diretor aprovou. Ordem nova: base (0), guerra (G1), árvore (1), G2, peças (2), acampamento (R1), Invernos (3) e o resto conforme `builds.md` 6.1. Vigiar na G1: cansaço de correr atrás e "arrancar os nomes" virar a melhor escolha sempre.
- 2026-12-24: Usuário: "A guerra não tem fim o diablo 4 não tem fim é cheio de eventos que até aliás, mudam o aspecto do mapa, a guerra pode até ter um fim até zerar mas depois o jogo tem que continuar". Diretor: a campanha acaba, a guerra não; eventos do mundo que mudam o mapa entram no desenho (`eventos.md`), com o primeiro grande bem cedo.
- 2026-12-24: Game designer: `eventos.md` (11 eventos que mudam o mapa, ritmo, cadernos) e guerra sem fim em `resistencia.md` e `builds.md`. Diretor aprovou. Ordem: 0, G1, E1 (Transbordo), 1 (árvore) e o resto conforme `builds.md` 6.1. Vigiar: barulho demais e peso dos eventos grandes.
- 2026-12-24: Usuário: "Veja como funciona o pós história e o multiplayer do diablo, veja também como funciona as árvores de habilidades e sistema de itens e atributos do diablo 4". Diretor pesquisou (só resumos de busca; os sites não abrem daqui) e comparou com `builds.md` e `expansao.md`. Já temos: Tormento (Inverno), Fosso e Masmorra do Pesadelo (Vigílias), Planos de Guerra (Rol), Paragon (Necrológio), Aspectos (Glosas). Faltavam e entram no desenho: quatro atributos, conjuntos com bônus, anéis e amuleto, juntar 3 peças em 1, terceira Letra por habilidade.
- 2026-12-24: Game designer: `builds.md` com atributos (Punho, Saber, Voz, Fôlego), sete grupos de dano, joias, selo, cinco conjuntos, 3 em 1 e terceira Letra. Diretor aprovou. Na fatia 0 entra só a conta em sete grupos, invisível. Fatia 3 pode ser partida em duas. Vigiar: Silêncio 124%, ficha cheia demais.
- 2026-12-24: Usuário: "Pode pocolar elementos também, fogo, raio etc coisas que fazem sentido". Diretor: elementos entram no desenho (cada um muda como se luta, combinam entre si e com os eventos do mapa).
- 2026-12-24: Game designer: elementos em `builds.md` 2.8 e `eventos.md` 2.4 (Osso, Frio, Fogo, Raio, Podridão; Luz só deles). Diretor aprovou. Frio e Fogo na fatia 1, Raio com a Cheia (E3), Podridão na 4.
- 2026-12-24: Usuário: "As peças dos equipamentos terão atributos também neh?". Diretor: sim; as 6 peças ganham linha de atributo do nível 4 de peça em diante, além das joias.
- 2026-12-24: Usuário: "Terão combinações de elemento também? Tipo cajado de foto, bota que dá resistência a fogo essas coisas sabe, da uma olhada nos atributos dos equipamentos do diablo 4". Diretor: sim; arma de elemento, dano e resistência por elemento nas peças, bônus por combinar peças.
- 2026-12-24: Game designer: atributo nas 6 peças (2.5), arma de elemento, dano e resistência por elemento e pares (2.9). Diretor aprovou, inclusive um elemento por cidade do Inverno 1 em diante. Armas de brasa e geada na fatia 1, com escolha na 1ª cidade. Desenho fechado por ora: a construção segue pela fatia 0.
- 2026-12-24: Usuário: "Eu quero que vc Monte um esquema de builds que ligam os tipos de dano com as habilidades, armudaruras e armas entendeu?". Diretor: oito builds de nível 30 em `esquema/builds.json`, conferidas contra as regras de `builds.md` por `esquema/montar.py`, que também monta a página. Servem de meta para o piloto quando a árvore e os itens existirem.
- 2026-12-24: Usuário: "As animações de trabalho não são prioridade pode deixar por último caso não precise disso agora". Diretor: o jogo não precisa agora; foram para o fim da fila, avisado ao Estúdio de Personagens.
- 2026-12-24: Usuário: "O que vc parece não estar entendo é que as classes tem que ter um vasto tipo de armas, magias, armaduras, habilidades. Como está assim? Tá bagunçado? Acha melhor centralizar isso e definir direito como isso vai fazer sentido junto?". Diretor: sim, estava espalhado e pobre (1 classe, 6 habilidades, 1 tipo de arma). Abre `livro/`, fonte única do conteúdo do jogador, com catálogos conferidos por script.
- 2026-12-24: Usuário: "Isso precisa ser bem organizado e bem decidido pra não virar bagunça: Armas, Atributos, Elementos, Sinergia, Equipamentos, Armaduras, Joias". Diretor: viram os capítulos do livro; cada sistema com um papel só, regras fechadas e um dono.
- 2026-12-24: Usuário: "Sabe aquelas coisa clássicas de rpg, crítico, paralisia, queimadura, sangramento essas coisa também tem que ter". Diretor: sim; o crítico por sorte volta (tinha sido cortado) e os estados ganham os nomes clássicos. Sangramento existe como regra, sem sangue na tela.
- 2026-12-24: Usuário: "A árvore de habilidades também estão com o game designer neh?". Diretor: sim; a árvore será refeita para 20 a 24 habilidades, em capítulo próprio do livro.
- 2026-12-24: Usuário: "Tudo relacionado ao combate tem quer ficar junto e bem definido no livro pra nao virar bagunça, quero um game designer. Experiente,. profissional que saiba de tudo, tem que prestar atenção no dps também pra não quebrar o jogo". Diretor: combate vira capítulo do livro; o Game designer ganhou regras de profissional de RPG de ação, com simulador de DPS e busca da combinação que quebra; depois, outro setor tenta quebrar de novo.
- 2026-12-24: Usuário: "Mas já adianto que como terá várias classes terão varios tudo relacionado aos combates". Diretor: toda classe chega ao mesmo tamanho do necromante; regras comuns, conteúdo por classe, com molde. Uma classe por vez.
- 2026-12-24: Usuário: "Não esquece das habilidades ultimates, os players adoram isso cada personagem tem que ter algumas". Diretor: toda classe terá várias; necromante com uma por escola; uma equipada por vez, em botão próprio; pico de dano com teto no simulador.
- 2026-12-24: Game designer: `livro/` pronto (11 capítulos, catálogos por classe, conferir.py, simular.py). Necromante com 24 habilidades, 6 Ultimates, 6 tipos de arma, 15 famílias de peça, 60 poderes, 9 conjuntos, 17 únicas e 17 builds; Capitão sem Paga como segunda classe; Barqueira, Defumadora e Dizimeiro em uma página. Diretor aprovou, menos o equilíbrio: a pior combinação dá 238% do meio, e o teto é 150%. Outro setor confere o simulador e tenta quebrar antes de a árvore ser construída.
- 2026-12-24: Roteirista (outro estúdio) conferiu classes, peças únicas e nomes: `personagens/classes.md` no branch deles. Diretor aceitou tudo, menos trocar "Veneno" por "Mofo" no Necromante (o usuário pediu nomes clássicos). Obrigatório: Defumadora sem "A casa toda" e sem contágio; Dizimeiro com o rol do dízimo e a jeira, sem dívida, juros nem penhor. A mesma classe pode repetir-se no grupo. Aplicar ao livro depois do ajuste de DPS.
- 2026-12-24: Combate: Arqueira, Forcado e Padeira lutam cada um do seu jeito; Domingos prende e bate de novo. Diretor rodou testes, robô e exportação e aprovou, inclusive a regra de aperto (vida e dano dos três vezes 1,5 para quem não morreu, desfeita na primeira morte). Fica anotado: iniciante de 3,04 para 3,65 mortes por vale. Próximo: fatia 0 com o Venâncio leve e as ações novas.
- 2026-12-24: Combate conferiu o simulador e achou erros que escondiam a força do exército; corrigido, a pior combinação chegava a 547% do meio. Fórmula simplificada para quatro partes. Hoje: 17 builds entre 85 e 120%; pior combinação até 147% da melhor build bem vestida e até 293% do meio. Diretor aceitou a meta nova como provisória (só o piloto confirma), manteve o Avançar do vale com a força de hoje e mandou fechar a defesa, que tinha build aguentando cinco vezes o meio.
- 2026-12-24: Versão com Arqueira, Forcado e Padeira no painel: 223 testes, 96 roteiros do robô, 45,0 MB. Fatia 0 lançada.
- 2026-12-24: DPS e defesa do livro fechados em conta. 17 builds entre 85 e 120% em dano, nenhuma abaixo de 76% do meio em defesa. Pior combinação: 146% da melhor build bem vestida em dano, 143% em defesa (272% e 427% do meio). Regras novas: uma proteção de cada vez; numa pancada só conta a maior redução. Diretor aceitou o limite de 1,5 vez a melhor vestida, provisório até o piloto jogar as piores. Fio novo fica com 2 graus: os pontos a mais voltam soltos e o piloto confere na fatia 1 se o vale não piora.
- 2026-12-24: Fatia 0 pronta e conferida pelo Diretor: 267 testes sem falha, 34 roteiros nas 3 telas, página de 41,3 MB abrindo no Chromium. Piloto igual ao de antes em 48 jornadas. Falta celular de verdade. Decidido: teto de menos dano recebido passa a 25%, como no livro. Lançada a G1, a guerra viva.
- 2026-12-25: G1, a guerra viva, pronta. O Programador mediu seis perfis: a última cidade nunca cai e quem ignora tudo fica com uma ou duas. Quatro metas do piloto falharam; a que importa: reconquistar rende 0,84 a 0,93 do que rende apagar fogos (meta até 0,8). Aceitas as quatro decisões dele (seta só se marcada, guarda parada durante a trama, cidade não muda de dono com ele a menos de 30 m, vale cala-se sozinho com menos de 3). Próximo: acertos da guerra, avisos amontoados, golpes novos e linha Do Claustro.
- 2026-12-31: Usuário: "Vc tem que entender que o jogo não é só do necromante então o design do jogo não pode ser inspirado nele". As telas passam a ter uma camada comum (o vale) e uma camada por classe: `interface/identidade/direcao.md`.
