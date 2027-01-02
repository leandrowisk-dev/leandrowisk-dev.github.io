# Vilar do Ermo: som

Tudo nasce em `sons.py`, por código: nada de fora, nenhuma licença de terceiros. O volume de cada efeito de todos está em
`projeto/interface/sons_do_jogo.gd`; o dos de uma classe, na ficha dela; o de cada música, em `projeto/interface/musica_do_jogo.gd`.

## De todos e de cada classe
- **De todos** (`projeto/sons/`): ferro, madeira, couro, cera e fogo. Sino, só o da vila (`sino_rebate`, `vitoria`, música).
- **De uma classe** (`projeto/sons/<classe>/`): só tocam a mando de `dados/classes/<classe>.json`, bloco `sons`. Osso, cova, campainha,
  velas e sinos graves são do Necromante.
- **Classe nova:** escreve o bloco `sons` na ficha com os nomes de `_ligar_a_classe`, ou `habilidade:<id>` para uma habilidade que só ela
  tem. O que não escrever não toca. `golpe_no_ar`, `golpe_pegou`, `critico` e `suprema_pronta` trocam o som de todos. Não se mexe em código.
- Prova: `testes/teste_sons_da_classe.gd`, com o Cavaleiro de `testes/classe_de_prova/`.

## Música
O tema é do vale em guerra: tambores, viola de arco e o sino da vila, em ré dórico, a 90 por minuto.

| Estado | Quando | O que soa | Volume |
|---|---|---|---|
| Calma | Ninguém desperto por perto (vale, mosteiro, cidades) | `musica_calma` (160 s) | -6 dB |
| Luta | Alguém desperto a menos de 16 m, e entre duas Ondas | `musica_luta` (64 s) sozinha | -6 dB |
| Ondas | Uma Onda com gente a menos de 16 m | `musica_luta` e, por cima, `musica_ondas` (21,3 s, só tambores e ferro) | -6 dB cada |
| Chefe | Quem manda desperto a menos de 26 m | `musica_chefe` (64 s) sozinha, com o toque `chefe` à entrada | -5 dB |

- Sobe de estado em 0,25 s mais a mistura (luta 0,25 s, Ondas 0,6 s, chefe 0,8 s). Só desce depois de 12 s no estado e 5 s de
  sossego, e leva 7 s a sair. Cair leva logo à calma.
- A calma volta onde parou; a luta e o chefe entram à vez na 1ª ou na 2ª parte. A camada das Ondas começa no ponto em que a luta vai.
- Parado o jogo (pausa, mapa, bolsa), a música fica a metade.
- Começa com a partida a andar, depois do primeiro toque.
- Laço: cada ogg tem uma entrada, que é o fim do próprio laço. A volta é o tamanho do arquivo menos `Som.LACOS`.
  Mudou o tamanho de uma música, mude lá.

## Golpes
- `golpe` tem três gravações, e a mesma não sai duas vezes seguidas. Cada uma: pancada de 250 a 50 Hz em menos de 0,1 s, couro no meio, estalo curto.
- Tudo em que um golpe dele acertou no mesmo quadro é uma pancada só: em mais gente, até 3 dB mais forte e 15% mais grave.
- Golpe que varre (`a_vista`): o ar (`golpe_ar`) sai quando a lâmina começa a correr, 0,15 s antes do acerto, e não ao armar. Os outros, como sempre.
- Pancada no chão (`golpe_no_chao`, só a forma com `no_chao`): `pa` a -9 dB no quadro do dano, acerte ou não em alguém.
- Quem bate sem parar ouve cada golpe até 4 dB mais baixo; parado uns segundos, volta o peso.
- Lacaios e ajudantes: 12 dB abaixo, no máximo um a cada 0,18 s.
- No máximo 4 cópias do mesmo som (`Som.IGUAIS`), menos os avisos de perigo, que nunca se cortam.
- Sala cheia: cada som comum entra 1 dB mais baixo por cada voz que já soa além de 3, até 7 dB. Os avisos entram inteiros. Vale em todo o jogo.
  É por volume, e não por limitador: na web os efeitos de barramento não chegam aos sons curtos.
- `"inteiro": true` na ficha da classe: nenhum outro som o corta a meio. Hoje só o estrondo do Ofício, que morria ao fim de 0,8 s dos seus 2,7.

## Cisterna de Pedralva
O eco da abóbada está gravado em cada som: na web não há eco ao vivo.

| Momento (`Eventos.no_lugar` ou outro) | Arquivo | Volume | Prioridade |
|---|---|---|---|
| A água vem sem ser ele (Maré 3 s antes, Almotacé 1,2 s) | `mare_avisa`: três pancadas nos canos e um cano oco que sobe uma oitava | 0 | Perigo: não se corta |
| Ele gira a roda | `comporta` | -3 | Ação dele |
| Um tanque enche, o outro vaza | `agua_sobe`, `agua_desce` | -4 e -7, menos 1 dB por metro, até 9 | Lugar |
| O fundo abre; a roda para | `pedra_arrasta`, `machado_preso` (já havia) | -4 e -12 | Lugar |
| Braseiro: acende, a água chega, apaga | `braseiro_acende`, `braseiro_apaga` (agudo e baixo), `braseiro_apaga` | -3, -11, -1 | Lugar |
| O chão em fogo das elites apaga-se | `braseiro_apaga`, mais agudo | -9 | Lugar |
| O ferro atola | `atola` | 0 | Prêmio |
| Passo dele num raso cheio | `passo_na_agua`, três gravações | -10 | Baixa |
| Almotacé: arma, corre, pega | `balanca` (acaba quando o golpe cai), `ferro_corre` com `alerta`, `golpe_grave` | -1, 0, -6 | Perigo os dois primeiros |
| Cravo: arma, prende, pega | `tenaz_abre`, `tenaz`, `malho` grave | -3, -2, -9 | Perigo o primeiro |
| Enquanto lá estiver | `ambiente_cisterna`, laço de 40 s: ar grave, um fio de água, pingos com eco | 0 | Fundo |

- O ambiente obedece ao volume dos **efeitos**: quem cala a música continua a ouvir onde está. Ambiente de outro lugar: nome `ambiente_*`, uma
  linha em `SonsDoJogo.AMBIENTE` e outra em `Som.LACOS`.
- Golpe com som próprio de outro inimigo: uma linha em `SonsDoJogo.DE_QUEM`. O Almotacé e o Cravo soam assim também nas Ondas e em Pedralva.
- Gente na água não faz barulho: a Lentidão dela renova-se quatro vezes por segundo em cada um, e tocava `pedrisco` (um aviso) sem parar.

## Habilidades com figura nova
| Habilidade | Som | Porquê |
|---|---|---|
| Estalar (`lacaio_estourou`) | `caixa_de_ossos`, novo | O chão racha, as costelas rompem em fila, fecham aos 0,3 s e os cacos caem, nos tempos da figura. Muitos no mesmo instante são um |
| Avançar (`exercito_avancou`) | `mortos_correm`, novo, no lugar de `ordem` | Um báculo e sete mortos a correr 0,45 s. Antes eram só as duas batidas |
| Ofício de trevas | O silêncio já existia (0,5 s); `estrondo` refeito | Tinha 86% da força abaixo de 150 Hz, onde o celular não toca: agora 72% |
| Cova (`cova_puxou`) | `erguer` mais grave | A mão que sai da cova não tinha som |
| Erguer, Cortejo, velas, Apagar, Corrente, Besta | Os de sempre | Acompanham a figura |

## Quem toca o quê (o que mudou de som)
| Acontecimento | Arquivo | Volume | Prioridade |
|---|---|---|---|
| Ele apanha | `dano` | 1 dB | Perigo: não se corta |
| A água vem aí | `mare_avisa` | 0 | Perigo: não se corta |
| Quem manda entra | `chefe` | 0 | Alta |
| Evento grande avisa | `evento` | 0 | Alta |
| Golpe dele, crítico | `golpe`, `critico` | -1 e -3 | Ações dele |
| Nível, vitória, vila ou Onda tomada | `nivel`, `vitoria`, `tomado` | -1, -3, -2 e 1 | Prêmio |
| Tormento aberto e ligado | `tormento` | 0 e -2 | Prêmio |
| Baú, achado, peças por raridade | `bau`, `achado`, `peca*` | -4 a 0, -2, -11 a 0 | Prêmio |
| Trocar de build | `build` | -1 | Menu |
| Tocar, confirmar, notícia | `toque`, `pronta`, `aviso` | -10 a -4, -7 | Menu |

## Web
Os efeitos tocam copiados no navegador, sem atraso. A música é lida aos poucos: copiada inteira pediria mais de 100 MB.
Por isso `project.godot` pede 340 ms de folga na web: um quadro demorado não a corta. O preço é a música (e o volume
dela) responder 0,4 s depois.

## Medido na mistura
Sala do Almotacé com 40 de pé e o piloto a lutar (`medir_som.py`; 0 dBFS = o máximo antes de distorcer).

| | Antes de baixar os comuns | Agora |
|---|---|---|
| Luta, pico | 2,0 a 6,7 dBFS | -0,9 e -1,7 dBFS |
| Luta, acima do máximo | 4 a 13 ms em 40 s | 0 |
| Tudo o que há de forte no mesmo quadro (não acontece a jogar) | 2,5 dBFS, 4,8 ms | até 1,2 dBFS, 0,2 ms |
| Efeitos por cima da música, na luta | 13 dB | 11 dB |

Com esta medida, música e efeitos desceram 1 dB os dois (`Som.FOLGA_DB`, -6).

## O que é conta e não ouvido
Pico, duração, espectro, emenda e volume estão medidos. Se o golpe tem peso, se a viola soa a viola e se a música cansa, só o ouvido do
usuário diz, no alto-falante do celular e com fones.
