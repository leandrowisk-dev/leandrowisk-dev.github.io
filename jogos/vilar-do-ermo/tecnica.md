# Vilar do Ermo: técnica

## Mapa (`projeto/`)
| Pasta | O que há |
|---|---|
| `cenas/aquecimento.gd` | Tela de carregamento: usa tudo uma vez antes da abertura (ver Aquecimento) |
| `cenas/provas.gd` | Põe cada defesa no ponto de ser vista, para o robô (`prova(...)`) |
| `cenas/principal.gd` | O jogo: abertura, pausa, mapa, bolsa, escolhas, vitória do vale, salvar. Cria a `Jornada` e entrega a tela, câmera e som |
| `jogo/` | Só regra (abaixo) |
| `mundo/` | Cenário, caminho, corrupção, mapa. Ver `mundo.md`. `cenas/mundo.tscn` é o campo de prova do cenário |
| `arte/` | Só desenho: `efeitos`, `rastro` (a luz da ponta da arma), `faixa_no_chao` (golpe junto), `carro_de_mao`, `sinais_dos_lugares` (feixe, covas e lajes acesas, velas, pedra da anta, olhar da ronda, mó), `sinais_da_defesa` (janelas apagadas, fio de luz, carros), `tranqueira`, `anel`, `seta`, `sombra_simples`, `pedreiro` |
| `interface/` | `hud`, `medidor`, `botao_acao`, `barra_do_chefe` (também a do dobre), `numeros`, `ficha_do_heroi` (a Bolsa), `tela_da_arvore` com `no_da_arvore` e `textos_da_arvore` (a Árvore e as builds prontas), `escolha` (cartões), `conselhos` (avisos da primeira vez e os da hora), `alvo_de_fora` (aponta quem corre fora da tela; `ponta_da_coluna`, `ponta_da_flecha` e `convite_do_lugar` herdam dela), `textos_dos_lugares` (frase, explicação e prêmio de cada tipo), `faixa_da_coluna` (recado grande da guerra), `voz` (de quem é a vez de falar), `painel`, `opcoes` (o que se guarda no aparelho), `tela_de_opcoes`, `seletor` (botões lado a lado, um escolhido), `sons_do_jogo` |
| `addons/pagina_leve/` | Só na exportação: encolhe as texturas dos personagens (ver Peso) |

Quem depende de quem em `jogo/`:
`Atividade` e filhas conhecem até `Bando`, mais o mundo; só `Jornada` e quem está acima dela as conhece.
`Lutador` ← `Comando`, `Palco` ← `Frade`, `Lacaio`, `Campones` ← `Luta` ← `Bando` ← `Defesa` (e as três filhas; `Linha`) ← `Conquista` ← `Habito`, `Coluna`, `FogoDeReuniao`, `Guarnicao` ← `Guerra` ← `TextosDaGuerra`, `Noticias` ← `Jornada` ← `Passeio` e `principal`.
| Arquivo | Faz |
|---|---|
| `jeitos/jeito.gd` e `jeito_*.gd` | O jeito próprio de lutar de um tipo, um arquivo por jeito: `arqueira` (Garça), `vara`, `pa` (Fornada), `ferrador` (Domingos). `investida` vem por cima do jeito de um chefe (`"investe": true` na ficha) |
| `flecha.gd` | A flecha no ar: reta, para no primeiro do lado do Venâncio, na parede ou no fim |
| `jornada.gd` | O jogo no mundo aberto: marcos, ossário, morte, viagem, tributo, encontros, seta |
| `conquista.gd` | Uma por cidade: tranqueiras, quarteirões, sino, chefe, dobre com ondas |
| `bando.gd` | Um grupo: longe (só lista), dormindo, acordado, vencido |
| `defesa.gd` | O plano do lugar: `compor` monta os grupos, `passo` age, `mira` diz aonde Avançar manda. Base = lugar sem defesa |
| `defesa_do_casal.gd` | A mensageira e o ferro da eira |
| `defesa_da_ponte.gd`, `linha.gd` | As duas linhas; `Linha` é uma: vagas, golpe junto, jeitos de abrir, recuo |
| `defesa_da_feira.gd` | Emboscadas, trecho falso e carros |
| `coluna.gd` | Quem marcha: `sair(de, para, tipos, forca, peso)`, estrada, praça. Longe é uma conta de metros; perto monta o `Bando`. `Coluna.ID` serve de destino no mapa |
| `guerra.gd` | A vila que não se rende: quantos são, quando tramam, contra quem, o que acontece à cidade, trégua e levas (ver A guerra) |
| `fogo_de_reuniao.gd` | O acampamento de quem se junta: um `Bando` parado e o gesto de apagar. `FogoDeReuniao.ID` serve de destino |
| `regente.gd` | Dá a vez aos eventos: um de cada vez, saco sem repetir, prazos só com sossego, Fome, rasto (ver Eventos do mundo) |
| `vez_do_recado.gd` | Um cartaz a cada 90 s, para a guerra, a coluna e os eventos: `pode()` antes de começar, `falou()` antes de avisar |
| `eventos/evento_do_mapa.gd` | Base de um evento: aviso, relógio, gente que vem, fim, save. `EventoDoMapa.ID` serve de destino no mapa |
| `eventos/transbordo.gd`, `nevoeiro_dos_rocadores.gd`, `lumes_a_janela.gd` | Um evento cada. Só regra |
| `textos_dos_eventos.gd` | Todo texto dos eventos |
| `mundo/cores_do_evento.gd` | Leva o evento à terra: pinta dois canais da mancha, anima a paleta e cobre o céu |
| `arte/sinais_do_evento.gd` | As covas do Transbordo e as luzes no chão |
| `interface/medidor_do_evento.gd`, `ponta_do_evento.gd` | Nome, relógio, nomes e Espanto no alto; a seta para quem está fora da zona |
| `guarnicao.gd` | A guarda de uma cidade dele: lacaios, raiz, quantos aguenta |
| `textos_da_guerra.gd` | Todo texto da guerra: recados, linha da tela, mapa, cartão |
| `habito.gd` | Do dano da última conquista tira o hábito, troca gente nos quarteirões livres e dá a frase |
| `mundo/caminho_de_estrada.gd` | Rota entre duas cidades pelos pontos da estrada, e pelo terreno até a praça |
| `noticias.gd` | O que os mortos contam, o que o mapa mostra, a frase da surpresa |
| `mundo/preparo.gd` | Depois do gerador, acha ferro, vagas das linhas, trechos e carros. Não gasta o sorteio dele: o vale é o mesmo |
| `lugares/atividade.gd` | Base das atividades do campo: chegar, usar, sair, esperar, chamar gente, dar por feito. Estados: livre, andando, fechada, feita |
| `lugares/atividade_*.gd` | Uma por tipo: covas, carvoaria, anta, ermida, arraial, pedreira, moinho |
| `lugares/atividades.gd` | Todas as da região: passo, botão, cerca, comporta, guardar |
| `heroi.gd`, `itens.gd` | Nível, pontos, peças e bolsa; todo número que cresce sai de `Heroi` |
| `ficha.gd` | Os números que a tela mostra (`numeros`) e o que muda ao vestir (`mudancas`): a mesma ficha feita duas vezes, com as contas da luta |
| `comando.gd` | O que é de um jogador: herói, corpo, contas, ordem de Avançar, alvo preferido. `Lutador.dono` liga o lacaio ao corpo |
| `poderes.gd` | Os poderes das Lendárias: onde cabem, a sorte e o número, o efeito pronto e o texto (ver Poderes) |
| `premios.gd` | As três Lendárias de uma cidade tomada, e o poder de uma Lendária que cai |
| `trevas.gd` | A contagem do Ofício de trevas: velas, silêncio, teto por alvo. Só regra; quem fere é a `Luta` |
| `arte/trevas_a_vista.gd`, `mundo/noite_das_trevas.gd` | As velas e a luz no chão; o céu que escurece vela a vela e o clarão |
| `vela_posta.gd` | Uma Vela posta: onde está (no chão ou nas costas de um lacaio), de quanto em quanto atira, quando acaba. Só conta; quem fere é a `Luta` |
| `arte/habilidades_a_vista.gd` | Sopro, gelo e cacos, vela, Apagar, chão em brasa, chamas do Tenebrário: dizem à malha única de `elementos_a_vista.gd` o que pôr |
| `classe.gd` | Lê `dados/classes/<classe>.json` |
| `conta.gd` | A conta única dos números (ver Conta) |
| `registro.gd` | Os efeitos ligados num herói: `quando / se / faz / limite` (ver Efeitos) |
| `despojos.gd` | Peças no chão, baús, prêmio de três, prêmio dos lugares |
| `guardar.gd` | O save único `user://mundo.json` (ver Save) |
| `partida.gd` | A luta sem mundo: só campo de prova dos testes |

`arte.py` refaz as texturas, `sons.py` os sons.

## Dados
`classes/necromante.json` (tudo da classe), `armas.json` (golpe por tipo de arma), `combate.json` (a conta), `efeitos.json` (vocabulário dos efeitos),
`regras.json` (luta básica), `rpg.json` (níveis, peças, inimigos), `mundo.json` (cidades, força, corrupção), `defesas.json` (as três defesas, notícia, dobre), `locais.json`, `resistencia.json` (a guerra), `familias.json` (nome, visual e linha fixa das armas), `pecas.json` (linhas, faixas, raridades e a ordem da ficha; **gerado** do livro).
A chave `_leia` explica as unidades. Posição = `(x, 0, -avanco)`.

### Dono
Nada em `jogo/` procura "o" herói. `Palco.meu` é o comando deste aparelho, e só `palco`, `partida`, `jornada`, `controle` e `despojos` o citam
(`teste_dono.gd` lê os arquivos e acusa quem fugir). Os outros perguntam `comando_de(quem)`, `heroi_perto(ponto)`, `lacaios_de(quem)`, `e_heroi(quem)`.
Corpo em uso tem `dono`. Sinal que é da tela só sai do herói deste aparelho (`Frade._neste_aparelho`).

### Classe, arma e gesto
- Classe nova = um arquivo em `dados/classes/`. `espacos`: quatro, na ordem das teclas; `escondido` = lugar guardado que a tela não mostra; `ultimate` à parte.
- Habilidade: `faz` é o verbo que o código conhece (`mandar_avancar`, `estalar_lacaio`, `erguer_cortejo`); `por_grau` são os números; `elemento` vazio = osso.
- **Regra e desenho andam separados.** `animacao`, `ritmo` e `_anim_s` dão o tempo, e são os de sempre. `gesto` é o que se vê no lugar dela:
  `Ator.agir(..., como)` toca o gesto na velocidade que faz o efeito dele cair no mesmo instante. `ator.acao` continua `attack` ou `cast`; o gesto está em `ator.gesto`.
  Gesto novo nunca muda dano, alcance nem ritmo. Precisa do segundo do efeito em `elenco.json` (o importador lê do `animacao.md`).
- `sai_de` = ponto do corpo em `pontos` (`osso` e distância dele). `Frade.ponto("mao")` dá o lugar no mundo.
- `armas.json`, `gestos`: os três golpes emendados. Até 0,38 s do gesto, corte seco; depois, mistura; passou de `emenda_ate_s`, recomeça.
- `rastro`: fita presa à ponta. No cajado, `ate_alcance` leva a fita até os 2,0 m em que o golpe fere (a ponta só chega a 1,35 a 1,70 m).
- Lacaio (`regras.json`): `malhas` sorteadas, `golpes.anims` alternados, com sorteio próprio (`Lacaio._aparencia`): nunca use `partida.sorte` para aparência.
  `malhas_guardadas.elite`: carregada, aquecida e testada, fora do jogo; a queda dela é `death_elite`. O lacaio de elite de hoje usa as três malhas, na escala de `rpg.json`.

- **Gesto mais comprido do que a regra**, em `como` (na ficha do inimigo): `de` = onde o gesto começa; `corrido` = não congela no aviso, anda mais devagar e chega à mesma hora
  (Fornada, `attack_2`); `pausa` = vai no passo dele até ali e espera a regra (Garça a atirar depois de recuar). Domingos usa `gesto_da_segunda` na martelada em quem já prendeu.
- O golpe que varre (`varre`) fere de uma vez quem estiver na fatia pintada: não depende de onde a pá está no quadro.
- `Lutador.recua_de_frente`: anda para trás sem virar (`walk_back`, cadência em `recuar_ms`). Só a Garça a tem: parada à espera, com alguém a menos de `tiro.recua_de_m`.
- A flecha nasce no osso `sec_arma`, com 90° no X (no osso a ponta é +Z; no modelo, +Y), e em 0,12 s entra na linha. Só o desenho: a regra continua a da linha pintada.

### Um texto grande de cada vez (`interface/voz.gd`)
Ordem: perigo, guerra, lugar, conselho. `Voz` guarda os pedidos e diz de quem é a vez; `Hud._falar` só mostra o novo depois de o anterior sumir. Pedido que espera demais vence.
| Quem pede | Como | Espera no máximo |
|---|---|---|
| O que importa neste instante da luta (`NA_HORA`; `Conselhos.NA_LUTA`) | `Eventos.perigo` | 2 s |
| Guerra: cartaz, ou uma linha | `hud.recado` / `hud.dizer_da_guerra` | sai com sossego / 5 s; um cartaz novo apaga as linhas |
| Lugar, nível, prêmio, chefe | `hud.anunciar` | 8 s; nome de lugar e de chefe, 4 s |
| Conselho, peça apanhada | `Eventos.aviso` | 14 s; nunca em luta nem com a barra do alto aberta |

### Peças: família, Poder, raridade e linhas (`pecas.json`, `familias.json`, `rpg.json` → `itens`, `quedas`; `jogo/itens.gd`)
- Raridade: `comum`, `magico`, `raro`, `lendario` = 0, 1, 2, 3 linhas sorteadas. Linha sorteada = faixa × (0,6 + 0,02 × Poder), só nos encaixes `sai_em`, sem repetir. Linha fixa × 0,90 a 1,10; armadura exata.
- **Linha nova:** no livro, depois `copiar_do_livro.py`; quem luta lê com `heroi.soma(...)` ou `vezes(...)`. `teste_ficha.gd` acusa linha que nunca muda a ficha.
- Teto e soma de tudo em `combate.json`. Menos dano: `Heroi.menos_dano(guarda)` multiplica armadura, passivas e Guarda, até 50%.
- Roubo de vida (`Frade.roubar_vida`) é a única linha que cura; conta a vida que saiu do alvo, até 1% da vida máxima por segundo na média de 5 s.
- Guarda (`regras.json` → `vida.guarda`): golpe de arma de alcance até 3 m em alguém a até 3 m. Hoje só a Pá. Sinal `guarda_ligou` (não confundir com `guarda_mudou`, que é das cidades).
- Uma peça = `{encaixe, familia, poder, raridade, fixa, extras, elemento}`. `familia` dá o nome, o visual e, na arma, o tipo de golpe. O **Poder** (10 a 60) nunca muda o visual.
- `fixa` e `extras` guardam os números **já arredondados** quando a peça nasce (`Itens.feita`, `Itens.sortear`): são os que valem e os que a tela mostra. Mudar a regra depois não mexe em peça guardada.
- Linha fixa = `a_cada_10` × Poder ÷ 10. Couro da Cova e Manto de Finados têm as delas em `pecas.json`; as outras usam a do encaixe.
- Cai qualquer Poder nos 10 abaixo do teto (`quedas.teto_do_poder_por_conquistas`); o prêmio da cidade é certo (`poder_por_ordem`). Poder, família e elemento saem de `_a_parte`: **não gastam o sorteio** da luta.
- `cai: false`: o Tenebrário só existe para quem já o tinha; espera o golpe próprio.
- Família nova: uma linha em `familias.json`, o `.glb` em `niveis_kit` ou `pinturas` (`elenco.json`) e a importação. `teste_familias.gd` acusa peça que falta e peça que sobra.
- `Ator.equipar(encaixe, qual)`: `qual` é o nome em `kits/<encaixe>` (`"0"` = roupa de baixo, `"b"` = Do Claustro).
- **Pintura só:** `opcoes.pinturas: {"b": 3}` põe a cor e a `_orm` do nível 3 dentro do `.glb` ao importar. A luz da Vara é a do próprio `.glb`. A Foice entra pelo mesmo caminho quando tiver o golpe (pintura 3, luz a 0).

### Ouro, Ferro e o pátio (`ouro.json`, `gente.json`; a fonte é `livro/ouro-e-mosteiro.md`)
- `jogo/precos.gd` faz todas as contas; `jogo/banca.gd` = o que Aldara tem (6 peças, relógio, recompra); `jogo/oficina.gd` = melhorar, trocar linha, desmanchar; `jogo/mosteiro.gd` junta os dois, o baú e as linhas à espera.
- Cada melhoria e troca recalcula de `item.de` (nascença), nunca do último número. A troca salva **antes** de mostrar as três.
- Gente: `mundo/gente_do_mosteiro.gd`, modelos só parados (`vestir_parado`); fala a 4,5 m, esconde-se a mais de 34 m, malho aos 0,63 s. Bancada, bigorna e baú são cenário de `mundo/regiao.gd`.
- Telas: `interface/tela_do_patio.gd` é a base de `tela_da_aldara`, `tela_do_rui` e `tela_do_bau`; `folha_de_celas.gd` desenha todas as celas em 4 camadas (cela nova não custa desenho). Texto de peça: só em `texto_da_peca.gd`.
- Sinais: `ouro_ganho`, `patio_abriu`, `no_patio_soou`.

### Três peças da mesma armadura (`conjuntos.json`; textos em `pecas.json` → `com_3`)
- `Heroi.com_3(familia)` devolve os números do efeito, ou `{}` com menos de três. Nada mais pergunta quantas peças há.
- Onde cada um age: Coveiro `Frade._deve_tropecar`; Copista `Frade.golpe_pegou`; Abade `Lacaio._medir`; Cristal e o relógio de Finados `Frade._passo_dos_conjuntos`; Garras `Comando.critico_em` (sorteia **no acerto**, por alvo, por cima do sorteio do golpe); Claustro `anda_preso` (gancho em `nucleo/lutador.gd`); Cova `Frade._dar_o_passo`; Finados `Frade.pela_metade`, lido em `regra_de` (o botão já mostra o custo).

### Poderes das Lendárias (`poderes.json`, **gerado** de `livro/dados` por `copiar_do_livro.py`; a fonte é `livro/lendarios-e-ultimate.md`)
- A peça guarda `poder_lendario = {id, sorte}`; o número sai sempre de `Poderes.numero(id, sorte)`, preso à faixa. Mudar a faixa no livro muda as peças que já existem.
- O que faz é um `efeito` com `quando / se / faz / limite` (ver Efeitos), ligado no `Registro` ao vestir. Poder novo feito das peças que já há não pede código: uma entrada no livro, copiar, e o teste dele em `teste_poderes.gd`.
- Verbos e nomes novos: em `efeitos.json`. Dois iguais vestidos: vale o melhor. `muda` diz a habilidade de que depende; sem ela na barra, "dorme" e aparece cinzento.
- **Poder que mexe no que ainda não existe não é copiado** (`copiar_do_livro.py` deixa-o de fora): não cai, não sai no prêmio nem no Livro. Fez-se a habilidade, basta tirá-lo da lista de espera do script.
- `Heroi.livro = {id: melhor sorte}`; `Oficina.desmanchar` guarda, `pode_gravar` e `gravar` gravam numa Rara ou Lendária, e `Precos.gravar` dá o preço. Gravada, a peça continua a render o Ferro de Rara se nasceu Rara (`nasceu`).
- **O primeiro prêmio ensina:** `Despojos.ensina()` diz se o prêmio à espera ensina, e `ficar_com` põe no Livro os poderes das recusadas, com a sorte mostrada. Vale uma vez por herói: a marca é `Heroi.livro_ensinado`, no save (sem ela, falso: jogo já salvo aprende no próximo prêmio, seja qual for a cidade, ou na primeira escolha em dívida). O cajado de brasa ou geada e a retomada não ensinam nem gastam a marca. Desliga-se em `lendarios.json`, `cidade.primeira_ensina_as_outras`.
- **Rui abre uma vez em Gravar:** `Conselhos.de_gravar()` pergunta a `Oficina.primeira_gravacao(heroi)`, que dá a peça sem poder (a vestida de mais Poder primeiro) e o poder do Livro que serve à barra, se houver com que pagar; `TelaDoRui.guiar(peça, poder)` deixa os dois escolhidos. O conselho visto chama-se `gravar`. Linha paga e por escolher vem antes; quem já gravou sozinho não o vê.
- Prêmio de cidade: `Premios.da_cidade`. Cidade tomada antes de haver Lendárias fica em `Heroi.a_escolher`, e o Santuário do mosteiro mostra **Prêmio**.
- Rara ou Lendária que fica no chão a mais de `longe_m`, ou apanhada com a bolsa cheia, vai para o baú (`rpg.json`, `quedas`; sinal `foram_para_o_bau`).

### Ofício de trevas, a Ultimate (`classes/necromante.json` → `habilidades.oficio_de_trevas`; variações em `arvore.json`)
- `Heroi.ultimate()` diz a escrita na Árvore (aba Brasa); não ocupa espaço da barra. Tecla R, botão `Trevas`.
- `Frade` acende no segundo do efeito do gesto; `Comando.trevas` conta, `Luta` fere. Sinais, por ordem: `trevas_acenderam`, `vela_apagou` (7), `trevas_calaram`, `trevas_estrondo`, `trevas_acabaram(fim)`. Morrer ou viajar larga-as.
- Teto por alvo e por uso: `teto_por_uso_pct` (chefe 20, forte 60), sobre o dano todo, contas do herói incluídas (`Trevas.cabe`). Quem não tem arma nunca entra.
- A recarga começa depois da última vela, nada a encurta, e vai no save (`recarga_da_ultimate`).
- O meio segundo de silêncio é `Som.silencio(s)`; o abanão, `regras.json` → `camera.tremor_do_estrondo`. Velas e luz saem na malha única de `elementos_a_vista.gd`: um desenho.

### Sopro, Vela posta e Apagar (`classes/necromante.json` → `habilidades`; graus, variações e passivas em `arvore.json`)
- O botão pede ao `Frade`; no segundo do efeito ele chama o verbo da habilidade e a `Luta` faz: `soprar`, `por_vela`, `apagar_todos`. Todos os que ferem em volta passam por `_em_volta_de`, que só devolve quem luta: quem foge sem arma nunca entra.
- **Sopro:** quem já está lento congela; os outros ficam lentos. Quem é ferido no gelo por um Estalar ou um crítico parte-o (`Luta.depois_do_golpe`, sinal `gelo_partiu`) e fere os vizinhos.
- **Vela posta:** `Comando.velas` guarda as acesas; `Luta._passo_das_velas` atira. Não conta como golpe dele. Morrer ou viajar apaga-as.
- **Apagar:** com ninguém a arder, `recusa_sem` recusa antes de gastar mana e recarga, e diz porquê (`recusou_porque`, "Ninguém arde" no botão). A mana sai por `devolver_mana`, com o teto dela.
- **O que se vê do Apagar:** cada chama fecha-se sobre si e vira fumo claro, e no chão a cinza recolhe-se até ele. São as formas 5 (onda) e 13 (fumo) com `w` = 0; com `w` = 1 são o lume e o fumo escuro do Tenebrário, que abre em vez de fechar. Nada amarelo no chão: `teste_brasa.gd` acusa.
- **Brasa funda e afins:** `Comando.brasas` são manchas de chão que ferem; `Comando.lumes` o que passa de um a outro. O dano que elas dão não dispara outro efeito.

### Tenebrário (`armas.json` → `tenebrario`)
- `Frade.velas_acesas` sobe uma por golpe que acerte alguém (uma, seja quantos forem). Com as sete, o golpe seguinte sai com o gesto `snuff`: em volta com o fogo, em leque de 6 m com a Mão Fria. Trocar de arma ou cair apaga-as; sem acertar por `sem_acertar_s`, apagam-se uma a uma.
- `velas.bicos` são os sete pontos da peça, medidos no modelo. As velas à volta de `Atacar` são as mesmas; azuis quando a arma é de frio.
- O `castical_de_trevas` de um save antigo passa a ser Tenebrário, com o mesmo Poder e linhas. A primeira vem sempre na 3ª cidade (`premios.gd`).

### Tiro do Cajado (`armas.json` → `cajado.golpe.tiro` e `cabo`; `jogo/bola_do_cajado.gd`)
- `BolaDoCajado` é filha de `LaminaFria`: anda em `_correr`, para em parede, na primeira pessoa ou no fim do alcance (`_acabar`). Onde rebenta, fere em volta (`_em_volta`), nunca através de parede. Gera mana uma vez.
- O golpe só mira em quem se vê (`Frade.ve`). Com alguém a menos de `cabo.a_ate_m`, sai o cabo no lugar do tiro, uma vez a cada `a_cada_s`: empurra e não gera mana. `Frade.golpe_de_agora` diz qual dos dois vai sair.
- Quem é atingido em volta recebe `"golpe_em_volta"`: conta como golpe para elemento e estado, mas não interrompe.
- Sinais: `Eventos.bola_saiu(onde, cor)`, `bola_rebentou(onde, raio, cor)`; raio 0 = não apanhou ninguém. Robô: `bola_no_ar`.
- Na Mão Fria, a lâmina substitui a bola; o cabo fica.

### Outras opções de importar
- `--soltos frasco_vida` traz um objeto de `props/` ou `kits/glb_leve/`; `--imagens frasco_vida_256` traz um ícone de `kits/icones/`. Os dois viram ids: `Dados.modelo("venancio-cardo/frasco_vida")`, `Dados.imagem("venancio-cardo/frasco_vida_256")`.
- `--parado`: gente que só fica de pé (Aldara, Rui). `--pecas cova,manto`: peças de kit pelo nome. O personagem pode estar numa pasta de dentro (`mosteiro/aldara-tourem`; guardado em `opcoes.pasta`).
- `--de` sem repetir as opções apaga as guardadas. O Venâncio está preso ao commit de 24 ações: o ramo já tem o de 35, com o Livro.
- `--claro 0.6` (`opcoes.claro` em `elenco.json`): comprime só o que é claro na cor, menos nas armas. É o que impede o capuz do Venâncio de estourar.

### Árvore, Caminhos e builds (`arvore.json`, `jogo/arvore.gd`; a fonte é `livro/`)
- `arvore.json` é **gerado**: `python3 projeto/testes/copiar_do_livro.py` copia do livro os nós desta fatia (64) e as seis builds (`na_etapa_2`); `--conferir` acusa diferença. Não editar à mão. O que o jogo diz diferente do livro está no próprio script (`AGORA`).
- `Heroi.nos` = {id: grau}. `falta_para(id, pode_refazer)` devolve o que falta ("" = pode); `escrever`, `raspar`, `provar`, `levar`, `escrever_build`. Tocar num nó nunca gasta: só `Escrever`. Trocar de Caminho ou de variação e apagar são de graça, em qualquer lugar fora da luta (`Jornada.pode_refazer()`, `regras.json` → `arvore.refaz_apos_s`).
- `Heroi.caminho()` e `regra_do_caminho()`; `Frade.regra_de(habilidade)` já traz grau, variação e Caminho somados. Quem usa a habilidade lê dali, e nunca de `rpg.json`.
- Procissão: `luta.gd` ergue sozinha. Pira: `estalar_lacaio` gasta um corpo. Mão Fria: `Frade.lanca()` e `lamina_fria.gd`.
- Passivas fixas entram na conta (`conta.gd`, parte da árvore); as que mudam com a luta passam por `Comando.do_momento`, todo quadro.

### Vida, mana, poção e esquiva (`regras.json` → `vida`, `esquiva`, `erguer`; `classes/necromante.json` → `vida`, `recurso`)
- **Vida:** só `frade.gd` mexe nela, por `mudar_vida`. Sobe por `beber()` ou `curar_por_item(n)` (atributo de peça, com teto por segundo), e por mais nada: nem Santuário, nem nível, nem corpo. `teste_dono.gd` acusa quem mexer por fora.
- **Escudo:** `ganhar_escudo(quanto, teto, dura_s)`. Apanha antes da vida e some no fim do tempo.
- **Beber:** a cura é no toque (`Frade.beber`). O gesto (`drink`, ou `drink_run` a correr) e a máscara de ossos estão em `classes/<classe>.json`, `beber`. A meio de um golpe não há gesto: o frasco aparece na mão pelo mesmo tempo. `arte/frasco.gd` é o frasco sem rolha, no ponto `frasco` (osso, lugar e giro); o fechado pende do cinto (`beber.no_cinto`, `Ator.pendurar`) e some enquanto o outro está na mão.
- **Mana:** `cabe_o_custo(n)`, `pagar(n)`, `ganhar_mana(n)` (golpe) e `devolver_mana(n)` (efeito: corpo, queda, passiva; tem teto por segundo, em `torneira.gd`). O golpe enche uma vez por golpe, seja qual for o número de pessoas: `armas.json`, `mana`. Custo de cada habilidade: `Frade.regra_de(id)["mana"]`.
- **Poção:** `ganhar_pocoes(n)`, `encher_pocoes()`. Sinais `pocoes_mudaram`, `bebeu`. Bebe sozinho se `Comando.bebe_sozinho` é 1; em -1 segue a dificuldade. O tempo de volta é da dificuldade (`Frade.volta_da_pocao`).
- **Esquiva:** ação "esquivar". Corta qualquer gesto antes do efeito, sem cobrar. Passa por gente (`Luta._separar`), não por parede nem linha fechada.
- **Erguer:** `erguer.modo` em `regras.json`. "sozinho" = os corpos se erguem por si (`Luta._passo_dos_corpos`) e não há botão Corpo. "botao" = toque ergue, segurar recolhe a mana. Trocar a palavra basta; conselhos, botão, tecla C e piloto acompanham. Os testes de `caso_de_partida.gd` abrem no modo "botao", para o corpo ficar no lugar; `teste_vida_e_mana.gd` prova o "sozinho".
- **Santuário:** `Jornada.no_santuario()` lista o que se pode fazer (descanso, mare, levar, deixar); `fazer_no_santuario(id)` faz. Uma opção: o botão Usar já a diz. Duas ou mais: abre os cartões (`santuario_abriu`).
- Estilhaço de osso: `estilhaco.gd`, filha de `lamina_fria.gd`.
- Botões: tamanhos e arcos em `hud.gd` (`TAMANHO`, `LUGAR`, `ARCO`). `teste_botoes.gd` mede folgas em seis telas. Habilidade que o nível não abriu não aparece.

### Elementos e estados (`elementos.json`, `jogo/estados.gd`)
- Elemento vazio = osso. `Estados.vezes(elemento, tipo)` dá o quanto cada matéria sofre.
- Sangramento: lascas brancas e um risco claro, nunca vermelho; dói mais em quem se mexe (`Campones.a_mexer`) e acumula, com pontos no ícone. Congelamento: parado dentro do bloco (`pose_no_gelo`), Vulnerável enquanto dura; chefe enche a barra em vez de parar.
- `poe_por_si`: habilidades que decidem elas o estado, e por isso não somam o do elemento.
- Queimadura, Lentidão, Atordoamento, Vulnerável. Trava tem descanso; o chefe não trava, enche uma barra.
- `Balde` faz o sorteio do crítico: sai na conta certa, sem série longa de azar.
- `arte/elementos_a_vista.gd` desenha todas as chamas e cristais num desenho só, 240 peças no máximo. A forma vai em `INSTANCE_CUSTOM.x`: 0 fogo, 1 frio, 2 vela, 3 luz no chão, 4 queimado, 5 onda, 6 coluna, 7 fagulha, 8 bloco de gelo, 9 lascas, 10 risco, 11 leque (y = até onde correu, w = cosseno da meia abertura, a frente é +Z), 12 caco (w = 1 osso), 13 fumo. Forma nova: um ramo no sombreador e uma linha em `ensaiar`, que a aquece.
- Tipos de arma em `armas.json` (cajado, pá). A pá usa o gesto `shovel_smash`.

### Conta
`combate.json` diz as partes, a ordem e os tetos. Dentro de uma parte as fontes somam; entre partes multiplicam; do mesmo `tipo` vale só a maior.
Cada fonte é `Conta.fonte(de, pct, tipo)`, e `de` diz em que parte cai. Avançar multiplica à parte até a árvore entrar.
Tetos (`tetos.campos`): o dano recebido nunca desce mais de 25%. Atributos existem, parados em 10: em 10 não mudam nada. Pelas passivas da Árvore sozinhas, 15% (`tetos.da_arvore`). `teste_conta.gd` compara 200 heróis sorteados com a conta antiga, inteiro a inteiro.

### Dificuldade (`dificuldade.json`, `jogo/dificuldade.gd`)
- Uma linha por dificuldade; Tormentos entram como linhas novas. `espera_da_investida` (0,5 no Difícil) é o que aperta quem luta de longe: mais vida e dano só castigavam quem luta de perto. Difícil medido, mortes por vale: sem build 0,5; fogueira 0,4; coveiro 1,0. Normal, iniciante: 0,2. Tudo multiplica o Normal, que é o `mundo.json` como está. `ouro` está pronto e ninguém o lê.
- `Jornada.trocar_dificuldade(id)` é a única porta. Vale já para quem dorme e para quem ainda vem; quem luta fica como nasceu. Em luta de chefe fica em `dificuldade_pedida` e entra quando ela acaba.
- `Campones.medir()` refaz vida e dano a partir de `_base` (o Normal): trocar e voltar dá exatamente os mesmos números. O limite do golpe aplica-se primeiro no Normal, depois a dificuldade, depois o limite dela (`teto_do_golpe_pct`).
- **Nada muda sozinho.** Saíram `folga`, `alivio`, `cabo_na_folga` e o que contava mortes para aliviar. A cidade tem sempre a mesma gente, e os especiais batem x1,5 da primeira cidade em diante (`defesas.json`, `aperto.especiais`).
- Segunda queda no mesmo lugar em Normal ou Difícil: `Eventos.dificuldade_oferecida`, uma vez por lugar (`quedas_em`, `ofertas`, no save; limpos na troca).
- Medida (16 vales CVP cada, mortes por vale). Fácil iniciante 0,0; Normal mediano 0,0. Difícil mediano: sem build 0,19; fogueira 0,25; fila gelada 0,56; coveiro 0,94.
  Tentado e desfeito: vida 1,5, dano 1,5, mais um atacante, poção em 40 s, limite 68. Deu 0,19, 0,50, 0,31 e 2,81: aperta quem luta de perto e quase não toca em quem luta de longe.
- Save: `dificuldade` no mundo. Sem ela, ou com uma que não existe: Normal.

### Opções (`opcoes.json`, `interface/opcoes.gd`; guardadas em `user://opcoes.json`)
- `Opcoes.por(nome, valor)` muda, avisa (`mudou`) e grava; `principal.gd` aplica (`_aplicar_opcao`). Regra de jogo não lê `Opcoes`. Opção nova: uma linha em `opcoes.json`, o nome na lista de `tela_de_opcoes.gd` e um caso em `_aplicar_opcao`.
- Lado e tamanho: `Hud.por_botoes(lado, tamanho)` espelha o arco, o Uso e o polegar de andar (`Direcional.a_direita`). O piloto do robô só joga com os botões à direita.
- **Letra mínima:** `Estilo.MENOR` (20). Texto que não cabe rola: `Rolo` (`interface/rolo.gd`; o conteúdo vai em `dentro`, o botão "Ver mais" aparece só quando sobra). Botão dentro de um `Rolo` responde ao levantar o dedo. No prêmio, o que não cabe no cartão lê-se em "Ver tudo". `teste_opcoes.gd` percorre todas as telas com a peça mais comprida.
- **Estrondo do Ofício:** `TrevasAVista._do_estrondo` calcula tudo do tempo desde a última vela e desenha no `MultiMesh` do `ElementosAVista` (nenhum desenho a mais; até 144 peças). `Conselhos` cala-se enquanto `Frade.faz_o_oficio()` e 1 s depois.
- **Letra maior:** `Estilo.letra`. Rótulo sai de `Estilo.rotulo`; botão, de `FichaDoHeroi.botao` ou `Estilo.por_letra`; texto desenhado usa `Estilo.corpo(n)`. `Estilo.crescer(no)` refaz o que já está montado; meta `letra_teto` limita onde não há espaço (cartões das builds). `teste_opcoes.gd` percorre as telas em quatro tamanhos e acusa texto cortado.
- Raridade sem cor: pontos na cela e, no chão, uma pedra pequena por ponto em cima do losango (`Despojos._forma`), numa malha só.

### Quanto eles batem no Venâncio (`mundo.json` → `dificuldade`)
- `dano_deles`: vezes o dano, por força do lugar: 1,5 no Casal (força 0), 2 dali em diante. `vida_deles` fica em 1. O dano nos lacaios não muda (`dano_em_lacaio_por_forca`).
- **Porquê:** com poção, mana e escudo, o piloto acabava o vale com 0,0 mortes. Mais tempo na poção (40 s), menos mana e mais vida deles, um de cada vez, não mudaram as mortes; só o dano mudou. O Casal leva menos porque é a primeira luta de quem começa. Medidas em `revisao/equilibrio-b1a.md`.
- **Limite** (`golpe`): um golpe sozinho não passa de 45% da vida de um Venâncio sem peças, do nível com que se chega àquela força (`nivel_previsto`; `Campones.vida_prevista`). Vale também para as levas pesadas da guerra (`pesar`). O que passa de 25% ganha o aviso no chão. `teste_golpe_deles.gd` percorre todos os tipos, forças 0 a 9.

### Efeitos
`efeitos.json` tem a lista fechada de nomes; nome fora dela é erro. `Registro.ligar(id, efeito)`, `aconteceu(quando, dados)`, `durante(nome)`.
O que nasce de um efeito não dispara outro, salvo `limite.saltos`. Verbo novo: `Registro.ensinar(nome, chamada)`. O exemplo `ordem_que_rende` está provado em teste e fora do jogo.

### Modelos por id
`Dados.modelo("venancio-cardo/peito/3")`; `slug` = corpo, `slug/encaixe/qual` = peça, `slug/objeto` = solto. Ninguém monta caminho de arquivo.
`Dados.precisar(quem, ids)` lê o que falta e solta o que mais ninguém pede; `dispensar(quem)` ao sair. `"vale"` pede corpos e soltos (`Aquecimento.modelos`). Peça de kit não se pede: `Dados.peca(id)` lê-a ao vestir e nada a guarda.

### Save (`user://mundo.json`, versão 9)
Um save da 2a (`salvo_v9_2a.json`, jogado pelo piloto naquele jogo) abre com os mesmos números: `teste_salvo.gd`.
Da 8 para a 9 entram `livro`, `a_escolher` (as cidades já tomadas ganham a escolha), `recarga_da_ultimate` e o nível 12; as Lendárias de antes ficam como estavam, sem poder. Saves de verdade: `salvo_v8_casal.json`, `salvo_v8_vale_lendaria.json`; roteiro `salvo-da-b3`.
Da 7 para a 8 `tinta` vira `ouro` e entram `ferro`, baú, banca e as linhas à espera; as peças ganham `de`, `melhorias`, `ferro`, `trocas` e `trancada`.
Da 6 para a 7 as raridades e linhas mudam de nome com os mesmos números, e a cura por queda vira Roubo de vida (`Itens.de_linhas_velhas`; tabela em `pecas.json` → `guardada`).
Da 5 para a 6 o nível da peça vira Poder (×10), e nível, `linha` e `tipo` viram `familia` (`familias.json` → `de_nivel`, `Itens.de_nivel`). Os números são os mesmos: `teste_familias.gd` compara com `salvos_numeros_de_antes.json`, gravado pelo jogo de antes. Peça que não se entende fica em `guardadas`, como veio.
Da 4 para a 5 o calor vira vida e a brasa vira escudo, com os mesmos números; os extras das peças mudam de nome e a barra ganha o Estilhaço no primeiro espaço (`_de_4_para_5`). Save de verdade: `salvo_v4_nivel_8.json`.
Da 3 para a 4 os graus e treinos comprados voltam como pontos e a Árvore abre em branco (`Guardar._de_3_para_4`; a cópia do save antigo fica).
`{versao, heroi: "h1", herois: {h1: {...}}, mundos: {h1: {regiao, regioes: {vale_do_ermo: {mundo, ...}}}}, ...}`. O herói e o mundo dele são separados; na cidade, `ja_tomou` (não volta atrás) e `dono` (de quem é agora) são separados,
e `contas_ganhas` é do herói. `rpg.json`, `salvar.reservado`: o lugar do que ainda vem.
- v1 e v2 são migrados ao abrir, e o arquivo antigo fica em `mundo-v2.json`. Migração nova: uma função por salto (`_de_5_para_6`), na fila de `Guardar.migrar`.
- `mundo-anterior.json` é o de instantes antes: estragou o principal, abre esse. O ilegível vira cópia.
- Save de versão mais nova que o jogo: abre sem gravar por cima. Campo desconhecido volta para o arquivo como veio.
- Testes com saves de verdade: `salvo_v2_no_meio.json`, `salvo_v2_vale_zerado.json`, `progresso_v1_ponte_tomada.json`.

### Notas por arquivo

- `defesas.json`: um bloco por tipo de lugar; `ligada: false` tira a defesa inteira. Lista `..._por_n` = com 0, 1 e 2 ou mais conquistas.
- Save, campos novos: `emprestados`, `noticias` e, por cidade, `defesa`, `cartao`, `tempo`. Save antigo abre sem eles: `testes/salvo_v2_vale_zerado.json` é um de verdade.
- `coluna` (só o jeito de andar e o prêmio) e `habito`: em `habito`, cada fonte tem `ligada`. Quando saem, quantos e o passo estão em `resistencia.json`.
- Save, hábito: `mundo.habito` e, por cidade, `baixas` e `golpes`. A coluna salva-se dentro de `guerra`; o campo `coluna` de antes da G1 é ignorado.

- `defesas.json`, `aperto` (gente a mais, por lugar e na estrada). Chefe que varre: `varre` em `rpg.json`.
- `Conquista.contar()` é a conta única de "quantos": o mapa arredonda, o cartão mostra o número.
- Inimigo novo: uma linha em `rpg.json` com `base` e multiplicadores.
- **Inimigo que luta diferente** (Capataz, Rezadeira, Almotacé, Caseira, animais entram assim):
  0. Quem atira de longe tem resposta: `defesas.json` → `quem_atira` põe uma Garça por quarteirão (menos no Casal); `regras.json` → `investida` (só conta a distância ao Venâncio; atravessa os mortos, que levam o golpe); e tiro acorda o bando inteiro.
  1. Ficha em `regras.json` com `"jeito": "nome"`. O jogo abre `jogo/jeitos/jeito_nome.gd` (`extends Jeito`). Sem o campo, luta como todos.
  2. No arquivo, só as perguntas que mudam: `pensar` (solto na luta), `na_vaga` (com lugar numa linha), `golpear`, `acertar`, `pegou`, `marco`.
     Do `Campones` servem `segurar_pose`, `ate_acertar`, `ate_travar`, `pausa`, `ferir`, `quem_leva`, `andar_ate`, `para_longe`.
  3. Aviso: `segura_anim_s` (em que pose para) e `segura_s` (quanto). `golpe_anunciado` pinta a fatia; `risco_anunciado`, a faixa reta.
  4. Quem não ocupa lugar em volta do alvo usa fila à parte: `partida.vez.pedir_fila("nome", quem)`.
  5. Linha em `rpg.json` (`inimigos`, com `desde_forca`) e peso em `composicao_por_forca`; `especiais` lista os que são poucos por grupo.
  A base `Jeito` não cita o `Campones`, e o `Campones` abre o jeito pelo caminho: senão os scripts fazem círculo e vazam.
- `nome` na ficha é o que a tela mostra: gente repetida pelo ofício, sem artigo ("Forcado"); quem é um só pela alcunha, com artigo ("o Cepo"). Nome de batismo, nunca.
  A derrota põe o artigo (`_quem_foi`, em `principal.gd`).
- **Os especiais entram por cima:** `Bando.compor` sorteia os comuns como sempre, `misturar` troca alguns com sorteio próprio, e `era` guarda quem saiu.
  Por isso `so_comuns` devolve exatamente o grupo de antes, e um especial novo não muda o sorteio dos comuns.
- Quem ataca de longe só mira de dentro de `camera.quadro` (metros em volta do Venâncio, na conta da tela deitada; `Palco.no_quadro`).
- `defesas.json`: `especiais_por_n` (quem é garantido em cada cidade), `segunda_fila_por_n` (Vara atrás da linha da ponte).
- Chefe de Pedralva: o Almotacé, com Domingos como par de elite (`junto`). Domingos sozinho de chefe repetiria a luta de Estêvão, sem ordem nem chamado.
- Botão novo: desenho em `interface/caras.gd`, para não gastar desenhos.

- Lugares do campo: `locais.json`, em `tipos`. `frio` é juntado por cima quando a cidade dona é dele. `repete_s` 0 = uma vez só. Acrescentados: `uso.chegando_m`,
  `uso.convite_m`, `respiro_s`, `folga_fora_s`, `veio_a_m`, `acorda_a_m`.
- Save, lugares: `usados` (feitos), `lugares` (id -> segundos até abrir), `gume`, `brasa`, `elites`. O que estava no meio recomeça. Save antigo: `usados` vale como feito.
- Para a cena, `Atividade.marcas()` diz o que acende no chão, `frase()` o que falta, `rotulo()` o que o botão diz, `cerca()` onde os lacaios não entram.
- Atividade nova: uma classe em `jogo/lugares/`, uma linha em `Atividades._init`, textos em `TextosDosLugares`, pontos em `mundo/locais.gd`.

### A guerra (`resistencia.json`, `jogo/guerra.gd`; o desenho está em `resistencia.md`)
Fases: `QUIETA` → `JUNTAM` → `ARMAM` → `MARCHAM` → `TOMAM` → `QUIETA`; e `TREGUA` entre levas. `Guerra.passo` corre na física, só com o jogo andando.
- **A conta é uma só:** `vao()` e `Guarnicao.aguenta_ate()`. Mapa, recado, linha da tela e desfecho leem a mesma, e não há sorteio no desfecho.
- `Guerra` não mexe no que é do jogador: emite `perdeu` e `premiou`, e a `Jornada` tira o marco e dá a peça.
- Cidade perdida: `EstadoDoMundo.perder` a põe em `retomada`; `Guerra.preparo_de(cidade)` diz quarteirões com gente, força, cabos, lenha; `Conquista.retomar(preparo)` monta.
  `ja_tomou` não volta atrás: é o que segura contas, ponto e calor.
- `conta` + `gente` = `entraram`, sempre. É a soma do cartão, e `teste_guerra.gd` a confere.
- Barra parada com ele na cidade: passados `vao_a_ele_s`, saem da praça e vão até ele. Sem isso, parado noutra rua, segurava a cidade para sempre.
- Com ele a menos de `refaz_longe_m` da cidade, ela não muda de dono: ninguém troca de lado à vista.
- Prêmios: `fogo.itens`, `praca.itens` (defender a cidade lá presente), `coluna.itens` em `defesas.json` e `retomada.itens`.
- Cortar a marcha da última reunião não cala o vale: recado próprio (`fica_o_fogo`), e o fogo fica revelado no mapa.
- Guarda: no Santuário da cidade, Usar deixa ou leva um lacaio. No mosteiro, no descanso, Usar ("Chamar") traz já a leva.
- Feitio ou localidade nova: uma linha em `feitios` ou `localidades`. `ligada: false` tira só aquele; a de cima tira a guerra inteira.
- Save: tudo em `guerra` (sem subir a versão). Save antigo não a tem: `Guerra.herdar` faz da gente do tributo a guarda; a quem já tinha as três dá guarda e raiz cheias, e marca a última reunião para `save_zerado_s`.

### Eventos do mundo (`eventos.json`, `jogo/regente.gd`; o desenho está em `eventos.md`)
- Evento novo: uma linha em `eventos`, uma em `paletas`, uma classe em `jogo/eventos` e o caso dela em `Regente._novo`. `ligado: false` tira só aquele; `ligados: false` tira todos.
- **Mancha com quatro canais** (`mundo/corrupcao.gd`): r = tomado, g = janelas mortas, b = evento, a = rasto. O canal guarda a distância até à borda, e a paleta diz até onde vai (`ev_cresce`):
  crescer e encolher é mudar um número, não repintar. r e g ninguém toca, por isso tudo volta como era. Com a paleta a zero, 15 vistas saíram iguais ponto a ponto às de antes.
- `CoresDoEvento` traduz a paleta em quatro números de sombreador (`ev_chao`, `ev_brilho`, `ev_mais`, `ev_cresce`), por `Blocos.tingir`. O céu é uma camada: `Ceu.cobrir(paleta, quanto)`, com `luz_minima`.
- Quem quer começar algo com cartaz pergunta a `guerra.recado.pode()`. O que acontece a meio e cai dentro dos 90 s sai numa linha (`Conselhos._alto`).
- Na beira da tela, no máximo `marcas_na_beira` (2), por urgência: `Hud._so_as_urgentes`.
- Transbordo: com nomes que já pagam uma cova, a gente demora `respiro_com_nomes_s` a vir, e à beira dela (8 m) não vem. Sem isso ninguém chegava lá: o piloto juntou 300 nomes e não gastou nenhum.
- Save: `evento`, `rasto` e `saco` no mundo; `fome` e `recordes` no herói. Sem subir a versão: save antigo abre sem eles.

## O que mudou em `nucleo/`
- `lutador.gd`: `anda_preso()`, a parte da velocidade que resta a meio de um gesto (0 = plantado, como sempre).
- `ator.gd`: `segurar(pose, segundos)`, a pausa na antecipação. Tempo da ação na física; `marco`, `soltar()`, `congelar()`, `levantar()` (sair da morte).
- `ator.gd`: `por_cima(anim, raizes, soltos, entra, sai)` toca um gesto só em alguns ossos, por cima do ciclo; `por_cima_em()` diz o segundo (-1 = nenhum). Não é ação: golpe e esquiva cortam-no. Só imagem.
- `ator.gd`: `encaixe_em(onde)` dá lugar e giro de uma coisa num osso; `pendurar(id, onde)` deixa-a lá. Serve para todo jogo.
- `lutador.gd`: sem corpo de física; equipe e `livre_em`. `camera_jogo.gd`: `desvio` e `enquadrar_pelas_regras()`.
- `robo.gd`: dedo por `Input`; passos `espera`, `quando`, `piloto`, `cena`. `dados.gd` guarda os modelos lidos.

- `eventos.gd`: sinais das defesas (`mensageira_correu`, `faixa_acesa`, `linha_abriu`, `trincos_bateram`, `emboscada_saiu`, `carro_caiu`, `noticia`, `coluna_*`...). Só deste jogo.
- `eventos.gd`, lugares: `atividade_comecou`, `atividade_parou`, `no_lugar(que, onde)` (som e nuvem), `andamento(onde, parte, cor)` (barra). Só deste jogo.
- `camera_jogo.gd`: `olhar_tambem(ponto, segundos, parte, recua)` divide o quadro com outro ponto.
- `robo.gd`: `por_foto` no `robo.json` (desenhos em cada foto); na saída o jogo para antes de calar os sons. Sem isso, um golpe no último quadro dava "resources still in use".

- `ator.gd`: `agir(..., como)`, `ponto(osso)`, `so_malha(nome)`, `falta_para_o_impacto()`. `dados.gd`: `modelo`, `precisar`, `dispensar`.
- `som.gd`: `silencio(segundos)` cala tudo e volta sozinho; `tocar(..., tom)` muda a altura. Servem para todo jogo.
- `lutador.gd`: `marca_pct()`, o que a marca de um poder soma ao dano recebido. `eventos.gd`: `trevas_*`, `vela_apagou`, `foram_para_o_bau`, `girou`. Só deste jogo.
- `eventos.gd`, etapa 2b: `sangrou`, `gelo_partiu`, `sopro_saiu`, `vela_cravada`, `vela_atirou`, `vela_tombou`, `chamas_apagadas`, `chao_ardeu`, `fagulhou`, `velas_da_arma`, `tenebrario_soprou`, `recusou_porque`. Só deste jogo.
- `eventos.gd`: `lacaio_golpeou`, `habilidade_saiu(nome, onde)`, `recarga_mudou`.

Servem para todo jogo: `ator.gd`, `dados.gd`, `robo.gd`, `enquadrar_pelas_regras()` e `interface/toque.gd` (o `Button` só ouve o primeiro dedo).

## Aquecimento (`cenas/aquecimento.gd`)
Na web, a placa só monta o sombreador (programa) quando o material é desenhado pela primeira vez, e o quadro espera. Por isso, antes da
abertura, tudo é desenhado uma vez por baixo do pano, na câmera e na luz do jogo, e os materiais ficam guardados (solto o último, o programa se perde).

- **Entra sozinho:** inimigo (`regras.json`, `rpg.json`), raridade, peça com modelo (`elenco.json`), som da pasta `sons/`, material de `Blocos`.
- **Entra à mão:** efeito novo em `Efeitos.ensaiar()`, pela função que o jogo usa; tela nova em `Hud.telas()` e `Hud.ensaiar()`; malha de personagem com várias em `regras.json` (as do lacaio já entram); malha solta nova em `Aquecimento.lista()` (objetos de `soltos`, como a flecha, já entram sozinhos).
- **Se alguém esquecer:** todo roteiro do robô falha com "fora do aquecimento: ..." (`principal.sem_aquecer()`), e `teste_aquecimento.gd` confere as listas.
- O relógio quase para no ensaio (`DEVAGAR`): com um quadro demorado, efeito curto sumiria sem ter sido desenhado.
- `Shader.new()` por objeto monta um programa por objeto. Divida um só, como `aviso_no_chao.gd`.
- O robô pula a espera (`Aquecimento.depressa`); o passo `{"carregando": true}` no roteiro a mostra no ritmo de verdade.

Medir na página exportada, no Chromium: `python3 jogos/vilar-do-ermo/medir_primeiro_uso.py [--nome depois] [--so jogando]`; `--comparar antes,depois`. Só os eventos: `--so eventos --uma-vez`.
O que vale em qualquer aparelho é a conta de programas montados durante o jogo, que tem de ser 0. Os milissegundos são do desenho por processador.

| Chromium daqui, desenho por processador | Antes | Depois |
|---|---|---|
| 200 s de partida de verdade, com o piloto: programas montados | 46 | 0 |
| A mesma partida: quadros acima de 200 ms, e o pior | 5, 661 ms | 0, 175 ms |
| Cada defesa pela primeira vez: programas montados | | 0 |
| A coluna (aviso, mapa, estrada, luta, queda): programas montados; pior quadro | | 0; 116 ms |
| A guerra (trama, fogo, queda, reconquista, última reunião, trégua, leva; `--so guerra`): programas montados | | 0 |
| Os sete lugares do campo (chegar, começar, cada acontecimento, prêmio): programas montados; pior quadro | | 0; 173 ms |
| 180 s de partida com o piloto nas covas e na carvoaria (`--so nos_lugares`): programas montados; pior quadro | | 0; 206 ms |
| 128 primeiras vezes: programas montados | 111 | 0 |
| Pior quadro: erguer; quarteirão cai; golpe pesado do Cepo | 2150; 2450; 752 ms | 110; 83; 128 ms |
| Página aberta até poder tocar em Começar | 9,3 s | 15,5 s |

Quadro comum nessas rodadas: 90 a 210 ms, porque quem desenha é o processador.

Medido e não feito: reserva de figuras prontas. Um grupo de 6 entra em cena em 4 a 17 ms; o sombreador custava de 250 a 2.000.

## Armadilhas
- **Quem foge saiu do grupo dos que lutam.** Quem lhe mudar o estado (recuar, tropeçar, gelar) devolve à luta alguém que ninguém consegue ferir, e a luta nunca acaba. `ver_queda`, `apanhar` e `tropecar` recusam em `FOGE`; estado novo que mude o que ele faz tem de recusar também.
- Medida longa com o projeto a mudar por baixo não vale: copie o projeto e meça a cópia.
- Caminho e parede: a célula encostada a uma casa é larga demais para uma direção só. `terreno_mundo.gd` lembra por quarto de célula ali; sem isso, quem dobra a quina de Pedralva ia e voltava sem fim.
- Imagem usada só em `_draw` não passa pelo aquecimento: leia-a no `_init` de quem desenha (`caras.gd`).
- No modo Compatibility, o sol com sombra é uma segunda passada somada **depois** da curva de tom: `tonemap_white` quase não segura o branco. O pano claro sai a 243 na tela com a imagem a 145, em qualquer mistura de sol e ambiente que mantenha o chão.
- Um `Lutador` guardado (`ultimo_golpe_de`) pode já ter sido solto quando o corpo assenta: use `Campones.caiu_por`.
- `draw_circle` e `draw_line` não se juntam num desenho só; `draw_rect` junta. Nós da Árvore usam retângulos.
- Scripts que se citam em círculo vazam ao sair ("resources still in use"). Respeite a ordem acima.
- Mudou `encolher.gd`? Apague `projeto/.godot/exported`: a Godot reaproveita a cena velha.
- Vão entre casas em que se cabe mas não se chega: `TerrenoMundo.fechar_bolsoes` tira do caminho. Sem isso um inimigo empurrado
  para lá travava o quarteirão para sempre.

- Grupo dormindo ocupa vaga entre os 8. Dois à espera podiam segurar todas, e um terceiro, com ele em cima do posto, nunca saía: a jornada parava.
  `Conquista._dar_lugar_a_quem_acordou` manda o parado mais longe para casa. Aparecia em 1 de 24 jornadas do iniciante.
- Texto com quebra de linha dentro de `VBoxContainer`: antes de ter largura ele quebra letra por letra, a caixa cresce e não volta. `mapa.gd` refaz o arranjo quando o mínimo muda.
- Atrás da câmera `unproject_position` devolve o lado contrário. Direção na tela: `AlvoDeFora.na_tela`.
- `conquista_aqui()` é nula em cima da ponte. Golpe, estouro e ordem usam `conquista_em_luta()`, com 12 m de folga.
- "Jogo novo" troca a `Jornada`: quem guarda referência a ela (aquecimento) tem de receber a nova.
- Porta que fecha sozinha: tire antes quem está no vão. A pedra da anta assentou com o lacaio da laje no corredor e nunca mais abria (1 em 12 jornadas do iniciante).
- Peça guardada abaixo do chão (`y = -50`): para saber se está perto, meça sem a altura.

## Robô: o que ele pode chamar na cena principal
- **Conferir:** `estado` (aquecendo, abertura, jogando, pausa, mapa, ficha, escolha, vitoria, opcoes, derrota), `vida`, `mana`, `pocoes`, `escudo`, `esquivando`, `estilhaco_no_ar`, `estilhaco_pegou`, `lacaios`, `contas`, `inimigos`, `corpos`,
  `nivel`, `pontos`, `pecas_no_corpo`, `pecas_na_bolsa`, `conquistas`, `etapa_do_casal`, `faltam(lugar)`, `onde_estou`, `marco`, `mortes`, `uso`,
  `destino_marcado`, `comecou`, `andou`, `pode_andar`, `golpeando`, `chamando`, `gesto_do_novo`, `desenhos_dele` (malhas do Venâncio), `gesto_valendo` (o gesto no instante do efeito), `lacaio_golpeia`, `ela_corre`, `ela_bate`, `ferro_tocou`, `linha_de_pe`, `linha_por`, `linha_recuou`, `chao_aceso`, `laminas_presas`, `portas_batendo`,
  `carros_caidos`, `de_costas`, `noticia_na_tela`, `coluna_fase` (espera, marcha, chegou), `coluna_restam`,
  `guerra_fase` (quieta, juntam, armam, marcham, tomam, tregua), `guerra_alvo`, `guarda_do_casal`, `dono_do_casal` (dele, livre, retomada), `no_fogo` (quantos), `fogo_aceso`, `ele_defende`, `leva`,
  `caidos_na_estrada(lugar)`, `habito`, `recado_na_tela`, `chefe_golpeia`, `ponto_do_golpe` (comeca, aviso, golpe, queda), `de_costas_na_tela`, `lugar_aqui` (livre, andando, fechada, feita), `lugares_feitos`, `covas_esperam`, `cova_brilha`, `anta_aberta`, `pedra_vem`, `mo_gira`, `mo_na_marca`, `escudo_alto`, `corpo_ao_alcance`, `inimigo_perto`, `luta_cheia`, `avancando`, `estourou`.
- **Dificuldade e opções:** conferir `dificuldade`, `dificuldade_pedida`, `opcao` com `"com": ["musica"]` (`conferir` aceita `com`). Chamar `ja_caiu_aqui(n)`, `chamar_chefe(cidade)`, `largar_raridades`. Botões: `Opções`, `Dificuldade Fácil`, `Música menos`, `Letra Maior`, `Mudar para Normal`.
- **Pátio:** chamar `ir_ao_patio(quem)`, `abrir_patio(quem)` (aldara, rui, bau), `dar_ouro(ouro, ferro)`, `vestir_armadura(familia)`, `sem_escurecer`. Ler `ouro`, `ferro`, `pecas_no_bau`, `a_escolher`, `primeira_linha`. Roteiros `patio`, `armadura-cova`, `armadura-manto`, `conjuntos`.
- **Lendárias e Ultimate:** chamar `dar_poder(id, encaixe, sorte)`, `por_no_livro([ids])`, `dever_lendaria(cidade)`, `por_a_recarga(s)`. Ler `poderes_na_bolsa`, `poderes_vestidos`, `poderes_no_livro`, `velas`, `ultimate_falta`, `trevas_a_vista`. Botões `Trevas`, `Ficar`, `Prêmio`, `Aba Gravar`, `Aba Brasa`, `Poder <nome>`.
  Roteiros `lendarias`, `gravar-no-vale` (o prêmio ensina, e o Rui abre em Gravar), `oficio-de-trevas`, `salvo-da-b3`, `peso-trevas` (pior quadro) e `peso-trevas-moinho`. Numa escolha de peças, tocar só marca; quem leva é `Ficar`.
- **Etapa 2b:** chamar `levar([habilidades], [nós])` (escreve e põe na barra), `montar_leque(n, metros, graus)` (gente parada com 900 de vida), `repor_tudo`, `acender_na_arma(n)`, `partir_o_gelo`, `vestir_a_ultima`. Ler `velas_na_arma`, `velas_cravadas`, `apagou`, `alguem_lento`, `alguem_arde`, `alguem_gelado`, `alguem_sangra`. Botões `Sopro`, `Vela`, `Apagar`, `Aba Frio`. Roteiros `frio`, `brasa`, `tenebrario`, `variacoes`, `estados`.
- **Chamar (builds):** `dar_arma(tipo, elemento, poder)`, `dar_familia(encaixe, familia, poder)`, `escrever_nos([ids])`, `por_estados(um, outro)`, `abrir_cova_a_frente`, `estalar_ja`, `ir_ao_marco`, `por_salvo_antigo(nome)`. **Ler:** `caminho`, `grau_de(id)`, `pontos`, `arma_na_mao`, `alguem_com(estado)`, `alguem_com_estado`, `lamina_no_ar`, `bola_no_ar`.
- **Chamar:** `dar_exercito(n)`, `dar_niveis(n)`, `dar_peca(encaixe, poder, raridade)`, `vestir_o_mais_cheio()`, `montar_investida(metros)`, `chefe_investe()`, `em_guarda()`, `mostrar_familias(armadura, arma)` e `mostrar_mistura(cabeca, peito, bracos, pernas, pes)` (só o desenho), `ver_de_perto(metros, inclina, volta)`, `por_corpo_a_frente`, `por_em(x, avanco)`, `ir_para_lugar(id)`,
  `ir_para_quarteirao(id, i)`, `vencer_quarteiroes(id)`, `vencer_chefe(id)`, `encher_dobre`, `tomar(id)`, `matar`, `perder_vida(n)`, `por_mana(n)`, `gastar_pocoes`, `dar_escudo(n)`, `montar_alvos(n, m)`, `a_volta_do_corpo`,
  `prova(qual, a, b, c)` (métodos de `Provas`: corrida, alcancar, ponte, na_faixa, sobram_dois, pelas_costas, trecho, rearmar, estouro_na_linha, pegadas,
  trecho_falso, na_estrada_de, duas_tomadas, coluna_sai, cortar, derrubar_da_coluna, coluna_chega,
  da guerra: tomada(id), com_guarda(id, lacaios, raiz), apressar (a fase muda já), longe, no_mosteiro, ao_fogo(m), limpar_fogo(ficam), ao_marco(id), gente_no_mato(n), ha_tanto(id, s), inimigo_novo(tipo, m), derrubar_o_novo, garca_recua(m), marcham_ja),
  lugares do campo: lugar_de_fora(id, m), no_ponto(id, "laje/1"), proxima_cova, cova_errada, ao_pe_do_veio, no_meio, quase_tudo_quebrado, comporta_quase, forno_quase, sem_guarda, na_vista_da_ronda, mapa_andado, no_mapa(id);
  eventos: `comecar_evento(id)`, `faltam_ao_evento(s)`, `falta_ao_rasto(s)`, `dar_nomes(n)`, `encher_o_espanto`, `dar_fome(n)`, `ir_ao_alvo_do_evento`, `limpar_a_luta`, `sossegar_o_recado`, `sem_encontros`
  (e para conferir: `evento` ("transbordo corre"), `rasto`, `nomes`, `nomes_abaixo_de_60`, `cacada`, `aviso_no_chao`, `elites`, `janelas_acesas`);
  `montar_roda(n, lacaios)`, `montar_pior_quadro`, `fechar_e_abrir`, `zerar_progresso`.
- Botões por nome: `Atacar Esquiva Poção Estilhaço Avançar Estalar Cortejo Uso Pausa Mapa Bolsa`, `Peça N`, `Vestir`, `Trancar`, `Aba Árvore`; na Árvore, `Aba Tronco|Mortos|Osso|Cova|Builds|Bolsa`, `Nó <nome>`, `Build <nome>`, `Escrever`, `Provar`, `Apagar`, `Espaço N`, `Fechar`, `Opção N`.

## Piloto (`testes/piloto_mundo.gd`) e medida
`medir_jornada.py --build fogueira|lamina_de_gelo|fila_gelada|ossada|coveiro|oficio` segue a build pronta e veste a arma dela; sem `--build`, joga sem Caminho e só de osso (a linha de base).
As linhas "aperto" dizem, por cidade, vida perdida, poções, vida mais baixa e segundos abaixo de 35%: decida por elas, as mortes são poucas para separar números.
**Gravar no vale (26/12, 32 jornadas, sem build).** O piloto veste a Rara que ganha com o poder que lhe pode gravar, e a jornada só fecha depois da visita ao pátio que vem com a última cidade. Tempo, nível e mortes param quando a cidade cai. A linha `gravar:` conta quem já gravou à saída da visita.

| | Já gravou, 2 cidades | Já gravou, vale | Gravações | Poderes no fim | Mortes | Minutos |
|---|---|---|---|---|---|---|
| Meta | 45% | 75% | 1 a 2 | 3 a 4,5 | | |
| Normal | 62% | 88% | 1,5 (antes 0,1) | 3,8 | 0,0 (antes 0,0) | 14,2 (antes 15,0) |
| Difícil | 69% | 91% | 1,8 (antes 0,2) | 4,2 | 0,2 (antes 0,4) | 18,2 (antes 16,6) |

`python3 jogos/vilar-do-ermo/medir_jornada.py --jornadas 16 [--ordens CVP] [--dificuldade facil|normal|dificil] [--ajuste dificuldade:niveis/dificil/dano_deles:1.6]`
Vai à cidade da vez, busca lacaios no marco, abre lenha, toca o dobre, veste e gasta pontos. Uma tentativa acaba quando o quarteirão cai ou ele morre.
Usa as respostas das defesas: corre atrás da mensageira, sai do chão aceso (se esquivar), bate na janela, Estala na linha, e manda
Avançar em trecho apagado metade das vezes (com `vagar` 2, nunca). `--ajuste defesas:casal/ligada:false` mede sem uma delas.
Corta a coluna metade das vezes (`--corta 0` a `1`); marca-a como destino, como o jogador.
Bebe com a vida em 45% (60% no sossego), esquiva com o botão em parte dos golpes que vê, e gasta a mana no Estilhaço guardando a das outras.
Depois de cada cidade, e com a bolsa cheia fora de um cerco, vai ao pátio: desmancha, vende, compra o que melhora mais de 6% e melhora o que veste (`--gasta 0` desliga). A meio de um cerco nunca sai: antes disso, 4 de 16 jornadas no Difícil perdiam a cidade e não acabavam. O registro de cada lote tem uma linha `RASTO` a cada 30 s, com onde está e o que quer.
Larga um evento em que ninguém cai há 45 s. Uma jornada que não acaba sai como "PAROU", com o lugar e quem estava perto; as que chegam ao fim do tempo (40 min) são cidades retomadas pela resistência.
Joga melhor que gente: sabe a distância exata e nunca se perde.

`--guarda arquivo.json` grava cada jornada; a saída traz poções por cidade, poções ao chegar ao chefe, parte da luta sem mana, vida perdida por luta, por lugar, e quando a coluna foi vista. Hábil: `--esquiva 0.9 --vagar 0.5`.
**Medida de antes do ouro em `revisao/equilibrio-b1a.md`.** Com ouro (16 CVP): Normal 0,0 mortes, 13,3 min, 2 359 de ouro ganho (256 quedas); Difícil 0,3, 17,6 min, 3 061. As tabelas abaixo são anteriores ao aperto e à coluna de 5 s.

**Com Lendárias e a Ultimate (etapa 2a).** O piloto escolhe o poder que serve à barra, guarda no Livro o que não tem, grava, escreve o Ofício no nível 6 e chega-se para o usar (4 inimigos a 5 m, ou um chefe).
| CVP | Mortes no vale | Minutos | Poderes no fim | Ofícios | De um chefe, por uso | Gravações | Sobra (ouro, Ferro) |
|---|---|---|---|---|---|---|---|
| Normal (16) | 0,0 | 15,5 | 2,8 (1 a 4) | 3,0 | 18,4% | 0,2 | 1 983, 0 |
| Difícil (16) | 0,2 | 16,0 | 2,8 (1 a 4) | 3,6 | 16,7% | 0,2 | 2 306, 1 |
| Fogueira (8) | 0,0 | 17,2 | 2,0 (1 a 3) | 4,2 | 19,9% | 0,1 | 2 195, 0 |
| Fila gelada (8) | 0,2 | 15,1 | 2,8 (2 a 3) | 4,0 | 19,0% | 0,2 | 1 881, 1 |
| Coveiro (8) | 0,2 | 17,2 | 3,0 (2 a 4) | 5,2 | 19,1% | 0 | 1 893, 0 |

**Etapa 2b, as seis builds (16 CVP cada).** O piloto usa o Sopro com dois à frente, a Vela com dois por perto, Apaga com três a arder e chega-se com o Tenebrário.
| Build | Normal: mortes | min | poderes | Ofício tira a um chefe, % | Difícil: mortes | min | poderes | Ofício, % |
|---|---|---|---|---|---|---|---|---|
| Ossada | 0,1 | 16,4 | 2,4 (1 a 4) | 19,9 (até 19,9) | 0,3 | 17,0 | 2,7 (1 a 4) | 17,9 (até 20,0) |
| Fila gelada | 0,0 | 16,1 | 2,4 (1 a 3) | 19,2 (até 19,9) | 0,1 | 19,1 | 2,8 (2 a 4) | 18,7 (até 20,0) |
| Ofício de trevas | 0,1 | 16,7 | 2,8 (0 a 5) | 17,9 (até 19,9) | 0,8 | 17,8 | 2,4 (1 a 4) | 17,2 (até 20,0) |
| Lâmina de gelo | 0,0 | 17,4 | 2,6 (1 a 3) | 19,2 (até 19,9) | 0,4 | 18,3 | 2,7 (1 a 4) | 15,9 (até 20,0) |
| Fogueira | 0,0 | 17,4 | 2,6 (1 a 4) | 19,8 (até 19,9) | 0,1 | 19,7 | 2,6 (1 a 3) | 18,8 (até 20,0) |
| Coveiro | 0,1 | 21,9 | 3,0 (2 a 4) | 17,8 (até 19,9) | 0,5 | 22,1 | 2,6 (1 a 4) | 19,0 (até 20,0) |
Entre a mais lenta e a mais rápida: 36% de tempo no Normal, 30% no Difícil. No Normal quase não morre, como já era na 2a.

**Teto das combinações** (`testes/medir_dano.tscn`, sem desenho: `godot --headless --path projeto --fixed-fps 60 res://testes/medir_dano.tscn -- --s=90 --sementes=4 --vagar=0`). Dano por segundo contra cinco que nunca faltam, nível 12, seis peças de Poder 30 com seis poderes a meio da faixa, contra o meio das seis builds: Ossada 114%, Coveiro 108%, Fogueira 99%, Lâmina de gelo 98%, Fila gelada 96%, Ofício 85%; **a pior combinação do simulador do livro, 108%** (limite 150%). `--sem=cera_nova` mede sem um poder.

`--conjunto <familia>` põe à força três peças da mesma armadura (o piloto não as junta). `--ajuste` aceita também `conjuntos` e `poderes`.
Se anda e não sai do lugar por 3 s, o piloto volta ao caminho da seta: antes disso, algumas jornadas paravam ao pé de Pedralva, em (146, -153).

Com as defesas, dano 0,36 e refugiados 0,16; 16 jornadas por linha, nenhuma travada (C = Casal, V = Vilar, P = Pedralva).
Cada célula é a pior etapa da cidade, por tentativa. Com 16 jornadas, uma morte muda uns 6 pontos.

| Piloto, ordem | 1ª cidade | 2ª | 3ª | Mortes | Minutos | Calor mínimo médio, pior quarteirão |
|---|---|---|---|---|---|---|
| Mediano, C V P | 100% | 94% | 89% | 0,2 | 15,3 | 41, 44, 34% |
| Mediano, C P V | 100% | 80% | 100% | 0,4 | 15,3 | 47, 31, 50% |
| Mediano, V C P | 100% | 100% | 94% | 0,1 | 15,5 | 59, 46, 46% |
| Iniciante (esquiva 0,35, vagar 2), C V P | 100% | 89% | 62% | 1,8 | 19,3 | 34, 22, 10% |
| Iniciante, C P V | 100% | **47%** (4º quarteirão) | 89% | 2,4 | 19,6 | 32, 6, 34% |
| Iniciante, V C P | 73% | 94% | 76% | 1,9 | 18,3 | 27, 38, 24% |
| Só colhe, com o ossário (8) | nenhum lugar | | | 0,1 | 40 | |

O ponto fraco é o 4º quarteirão de Pedralva para quem vai lá direto do Casal: já era 55% antes das defesas. Tentado e medido ali, iniciante:
| Mudança | Resultado |
|---|---|
| Refugiados em todo grupo (o desenho) | 19 a 24% |
| Sem refugiado naquele quarteirão (**ficou**) | 47% |
| Mais: dano 0,32; 0,28 | 39%; 32% (24 jornadas): o dano não é a causa |
| Mais: sino dele calado até n = 2 | 50%: igual |
| 2 emboscadas com n = 1; nenhuma | 21%; 20%: não é a emboscada |

Com a coluna e o hábito (passos 8 e 9), 16 jornadas por linha, nenhuma travada. Pior etapa de cada cidade, por tentativa; "sem" = os dois desligados, medido no mesmo dia:
| Piloto, ordem | 1ª | 2ª | 3ª | Mortes, com e sem | Minutos, com e sem | Colunas cortadas |
|---|---|---|---|---|---|---|
| Mediano, C V P | 100% | 100% | 94% | 0,1 e 0,1 | 15,4 e 15,2 | 6 de 16 |
| Mediano, C P V | 100% | 94% | 94% | 0,2 e 0,4 | 14,9 e 15,3 | 5 |
| Mediano, V C P | 94% | 100% | 94% | 0,1 e 0,1 | 15,4 e 15,5 | 7 |
| Iniciante, C V P | 100% | 89% | 67% | 1,2 e 1,8 | 18,8 e 19,3 | 5 |
| Iniciante, C P V | 100% | **47%** | 89% | 2,6 e 2,4 | 20,3 e 19,6 | 13 |
| Iniciante, V C P | 70% | 94% | 73% | 1,8 e 1,9 | 18,7 e 18,3 | 7 |

As diferenças cabem no sorteio: as duas peças mudam a história, não a dureza. Quem corta vence a coluna em 93 a 100% das tentativas (mediano, 83 a 100%), e cada
corte tira 8 da última cidade. O hábito depois da primeira cidade é quase sempre "golpe" (54 a 74% do dano), porque ainda há poucos lacaios; depois da segunda varia.

Cada defesa desligada, iniciante, C V P (contra 1,8 mortes com todas): Casal 1,4, Ponte 2,3, Feira 0,7 mortes. Sem a Feira, o primeiro
quarteirão de lá vai de 62 para 94%. A linha da ponte não deixa Vilar mais difícil que os grupos soltos de antes: muda o jeito, não a dureza.
Mediano: `dano_por_forca` 0,40 derruba o 4º quarteirão de Pedralva em segundo a 67%; `golpe_junto_a_cada_s` 3,0 não muda nada.

### Medir a guerra (`testes/medir_guerra.tscn`)
`godot --headless --path projeto --fixed-fps 60 res://testes/medir_guerra.tscn -- --perfil=impede --sementes=0-5 --minutos=60 [--esquiva=0.35 --vagar=2]`
Perfis: `impede` (corta marchas), `reconquista` (ignora, e 10 min depois vai buscar), `ignora`, `maior`, `derruba` (apaga fogos), `nomes`. Uma linha `GUERRA {json}` por jogo.

8 jogos de 60 min por célula (iniciante, "derruba" e "nomes": 16); mediano / iniciante. Tempo na guerra = depois da 1ª conquista. O piloto joga melhor que gente: nunca se perde e decide na hora.
| Perfil | Tramas por 20 min | Quedas por hora | Mortes por hora | Tempo na guerra | Minutos em evento por hora | Minutos livres por hora | Peças por min |
|---|---|---|---|---|---|---|---|
| Impede (corta marchas) | 2,5 / 2,3 | 0,1 / 0,2 | 0,6 / 3,3 | 14 / 12% | 7 / 5 | 36 a 50 / 45 a 54 | 1,17 / 1,09 |
| Derruba (apaga fogos) | 2,4 / 2,2 | 0,2 / 0,2 | 0,9 / 2,8 | 24 / 22% | 12 / 12 | 27 a 38 / 32 a 41 | 1,35 / 1,28 |
| Só defende a maior | 2,1 / 2,0 | 1,1 / 1,6 | 1,4 / 4,0 | 11 / 14% | 15 / 13 | 33 a 49 / 33 a 46 | 1,08 / 1,20 |
| Ignora e reconquista | 1,6 / 1,6 | 2,4 / 2,2 | 1,8 / 5,0 | 14 / 15% | 18 / 16 | 24 a 39 / 32 a 39 | 1,18 / 1,09 |
| Ignora tudo | 1,2 / 1,3 | 1,8 / 1,9 | 1,3 / 4,6 | 1 / 1% | 16 / 16 | 37 a 50 / 42 a 50 | 0,99 / 0,92 |
| Arranca os nomes | 0,7 / 0,7 | 0 / 0 | 2,1 / 6,7 | 5 / 7% | 20 / 13 | 35 a 41 / 36 a 48 | 0,90 / 0,82 |

Medido com os eventos ligados e o piloto com juízo (2026-12-25). "Livre" = depois da 1ª cidade, sem guerra nem zona de evento; o mínimo do desenho é 20.
**Juízo** (`piloto_mundo.gd`, `--juizo=0` desliga): com menos de 50% de vida e nenhuma poção, e um evento, um fogo ou um chefe à espera, vai antes ao Santuário encher as poções. Sem isto ficava no Transbordo até morrer: iniciante, `derruba` 5,1 e `nomes` 8,8 mortes por hora, contra 4,3 e 6,1 com os eventos desligados (as mesmas 8 sementes); depois do vale tomado, 1,3 e 2,1 contra 0 e 0,1, quase sempre a caçada ou a gente do fogo com 10 a 40% de calor 20 s antes.
**Ruído:** cada jogo varia muito (0 a 7 mortes). Com 6 sementes o erro passa de 0,6 por hora: não compare células com menos de 16. O "2,5" do iniciante que apaga fogos, antes dos eventos, era sorte: com 24 sementes, até aos 32 min, 2,7 naquele código e 3,1 depois, diferença dentro do erro. "Arranca os nomes", 16 sementes: 6,9 antes dos eventos e 6,7 hoje.
**Perder de propósito:** reconquistar ÷ apagar fogos = 0,87 / 0,85 (meta era até 0,8; aceito pelo Diretor).
Eventos por hora: Transbordo 2 a 4 (perto de metade solto por ele), Lumes 0 a 5, Nevoeiro 0 a 2.

O que segue foi medido antes dos eventos. Apagar o fogo: 39 de 39 e 35 de 35; a última reunião de quem arrancou os nomes, 12 de 12 e 12 de 13. Reconquista cedo (menos de 4 min): 8 de 8 e 10 de 10; tarde (mais de 8): 8 de 10 e 8 de 10.
Primeira trama, para quem não faz nada: o Casal aguentou em 24 de 24 (12 jogos de quem ignora, 12 de quem ignora e reconquista).
Só quem apaga fogos ou arranca os nomes cala o vale: a primeira trégua vem aos 24 a 37 min (mediano) e 27 a 33 (iniciante).
Até a primeira conquista nada mudou com a guerra: mediano, Casal 2,3 a 2,4 min antes e depois, nível 3; Vilar 5,8 e 6,0; iniciante, Casal 2,8 a 2,9 e 2,9 a 3,0.

### Com e sem as atividades do campo (`--lugares 1`, `testes/piloto_lugares.gd`)
O piloto faz os sete lugares no caminho de cada cidade, com enganos de gente (esquece uma cova em 6%, erra o compasso em 0,1 s). Mediano: 16 jornadas por linha; iniciante: 12 sem, 20 com.
| Quem | Mortes, sem → com | Minutos, sem → com | Nível ao fim | O que mudou |
|---|---|---|---|---|
| Mediano, C V P | 0,3 → 0,2 | 16,0 → 23,2 | 8,2 → 8,9 | Vence o chefe do Casal na primeira: 89% → 100% |
| Mediano, C P V | 0,5 → 0,4 | 14,5 → 23,3 | 8,2 → 8,9 | Chefe de Vilar 94% → 84% |
| Iniciante, C V P | 2,5 → 1,4 | 20,1 → 27,1 | 8,8 → 9,0 | Chefe do Casal 63% → 95%; de Vilar 75% → 91% |

Diferenças de uma ou duas mortes em 16 jornadas são acaso; só a do iniciante é grande. Nenhum prêmio foi mexido. Ermida: o iniciante morre 9 vezes em 20 (o Cepo da porta, sozinho); o mediano, 1 em 32.
Covas: o iniciante acerta em 8 de 20.

## Peso
- Pior quadro permitido (roteiro `peso`, 7 lacaios de malhas misturadas e 8 inimigos): **96 desenhos, 129 mil triângulos, 125 MB de vídeo**. Com o Venâncio cheio: 120, 204 mil e 155.
- Coluna em cena, com 8 deles e 5 lacaios: 122 desenhos, 166 mil triângulos.
- Os 330 a 360 desenhos no primeiro quadro depois de fechar e abrir o jogo eram a folha dos botões (`caras.gd`), desenhada uma vez por cena: o robô só desenha nas fotos, e contava-a.
  `robo.gd` agora desenha um quadro antes de contar, sempre que a cena é outra.
- Com o Transbordo na praça de Pedralva (roteiro `peso-transbordo`): 102 desenhos, 131 mil triângulos, 8 inimigos e 7 lacaios.
- No mosteiro: 63 a 69 desenhos; telas do pátio, até 88; bolsa, 104 a 109; armadura inteira de Cova ou Finados em luta, até 117 e 84 mil triângulos.
- Página: **32,9 MB** (era 38,2 e, antes do webp, 46,7; teto 50, meta 42). O que segura: Venâncio leve, `--enxuto` (sem malhas de longe e de sombra) e `addons/pagina_leve`, só no pacote exportado:
  as imagens do elenco viram webp com perda (corpos e gente: cor e emissão até 512, resto até 256; peças de kit: cor 256, brilho 128, e relevo 128 em braços, pernas e pés). Pesam menos no pacote; na memória de vídeo contam como imagem sem compressão, por isso o tamanho conta aqui.
- **Memória de vídeo na página, medida na etapa 2a: 131,6 MB** (94,1 de imagens), acima do nosso teto de 125 (**resolvido: 94, linha seguinte**). O jogo da B3 já dava 131,0 pela mesma medida; os 104,8 abaixo são de antes das armaduras novas, da Aldara e do Rui. O Ofício e as Lendárias somam 0,6. Falta emagrecer.
- **92,8 a 93,9 MB (60 de imagens) na pior luta com Transbordo; até 95,7 com o Venâncio cheio.** As cinquenta peças de kit ficavam todas na placa: 40 MB de imagens e 7 de malhas. Agora `Dados.peca(id)` lê a peça ao vestir e ela sai ao despir; `Aquecimento.vistos` guarda uma cópia do material com imagens de um ponto, que segura o sombreador e não a imagem. Nenhuma imagem encolheu. Vestir pela primeira vez não monta programa (`--so pecas`). Peça nova já não pesa no vídeo, só na página.
- Etapa 2b: 112 desenhos e 132 mil triângulos na pior luta, 149 no Moinho (igual), vídeo 96,9 MB na pior luta e 98,6 com o Venâncio cheio; nenhum programa montado na primeira vez de nenhuma habilidade nova (`medir_primeiro_uso.py --so novas`).
- Página da etapa 2a: **34,4 MB** (35,0 com os testes, a que se mede). Com o Ofício ligado: 112 desenhos no pior quadro, 149 no mapa do Moinho (igual a sem ele), e nenhum programa montado na primeira vez (`medir_primeiro_uso.py --so oficio`).
- **Memória de vídeo na página**, pior luta com Transbordo (`medir_primeiro_uso.py --so memoria`): **104,8 MB**, 70 de imagens. Com todas a 512 eram 174,6; antes do webp, 66,6. Teto nosso: 125. Peça nova maior que isto? Meça antes.
- A página (`estudio-jogos/web/index.html`) guarda os pedaços em **texto denso**: 13 bits em cada 2 letras, 23% de sobra em vez dos 33% do base64. Vale para todo jogo exportado daqui em diante.
- `lod_bias` alto em `sombra_simples.gd`: sem ele, em tela pequena o forro do capuz fura o pano.

### Crescer além de um pacote (plano, nada construído)
**A página de hoje não permite:** baixa e junta todos os pedaços antes de abrir o jogo. Falta pouco, e a Godot já aceita `.pck` com o jogo a correr (provado: `estudio-jogos/guias/godot.md`, "Pacote separado na web").
1. **Base** (abre já): motor, vale, Venâncio nos níveis 0 a 3, gente de hoje. **Por classe:** corpo, sete kits, lacaios dela (perto de 6 a 8 MB). **Por região:** texturas, casas e gente só dali (2 a 4 MB).
2. **Exportar:** uma predefinição por pacote, com filtro de recursos; `exportar.py` parte cada `.pck` como já parte o principal, com a versão do jogo no nome.
3. **Página:** `remontar(nome)` à vista do jogo. Ele pede por `JavaScriptBridge`, a página junta os pedaços e grava em `user://`; `ProjectSettings.load_resource_pack` abre. Pacote de outra versão é recusado.
4. **Quando pedir:** a classe, ao escolher o herói; a região, a 150 m da saída do vale ou ao marcar a viagem, atrás do mapa. Sem rede, o jogo diz isso e fica onde está.
5. **Cuidados:** o que chega passa pelo aquecimento na tela da viagem, senão engasga; save que pede pacote ausente abre no mosteiro com o corpo base.
6. **Onde moram:** na mesma página. O teto de 50 MB é nosso, pelo tempo de espera no celular, e vale para o que abre já; o host só limita cada arquivo (32 MB) e cada envio (64 MB). Não construir ainda.
Primeiro candidato: os níveis 4 a 6 do Venâncio, perto de 6 MB, que ainda não caem no jogo. Reserva: motor em xz pouparia 3,5 MB, mas pede um decodificador na página.
