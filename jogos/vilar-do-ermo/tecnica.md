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
| `interface/` | `hud`, `medidor`, `botao_acao`, `barra_do_chefe` (também a do dobre), `numeros`, `ficha_do_heroi` (a Bolsa), `tela_da_arvore` com `no_da_arvore` e `textos_da_arvore` (a Árvore e as builds prontas), `escolha` (cartões), `conselhos` (avisos da primeira vez e os da hora), `alvo_de_fora` (aponta quem corre fora da tela; `ponta_do_evento`, `ponta_da_flecha` e `convite_do_lugar` herdam dela), `textos_dos_lugares` (frase, explicação e prêmio de cada tipo), `voz` (de quem é a vez de falar), `painel`, `opcoes` (o que se guarda no aparelho), `tela_de_opcoes`, `seletor` (botões lado a lado, um escolhido), `sons_do_jogo` |
| `addons/pagina_leve/` | Só na exportação: encolhe as texturas dos personagens (ver Peso) |

Quem depende de quem em `jogo/`:
`Atividade` e filhas conhecem até `Bando`, mais o mundo; só `Jornada` e quem está acima dela as conhece.
`Lutador` ← `Comando`, `Palco` ← `Frade`, `Lacaio`, `Campones` ← `Luta` ← `Bando` ← `Defesa` (e as três filhas; `Linha`) ← `Conquista` ← `Habito`, `Noticias` ← `Jornada` ← `Passeio` e `principal`.
| Arquivo | Faz |
|---|---|
| `jeitos/jeito.gd` e `jeito_*.gd` | O jeito próprio de lutar de um tipo, um arquivo por jeito: `arqueira` (Garça), `vara`, `pa` (Fornada), `ferrador` (Domingos). `investida` vem por cima do jeito de um chefe (`"investe": true` na ficha) |
| `flecha.gd` | A flecha no ar: reta, para no primeiro do lado do Venâncio, na parede ou no fim |
| `jornada.gd` | O jogo no mundo aberto: marcos, ossário, morte, viagem, encontros, seta |
| `conquista.gd` | Uma por cidade: tranqueiras, quarteirões, sino, chefe, dobre com ondas |
| `bando.gd` | Um grupo: longe (só lista), dormindo, acordado, vencido |
| `defesa.gd` | O plano do lugar: `compor` monta os grupos, `passo` age, `mira` diz aonde Avançar manda. Base = lugar sem defesa |
| `defesa_do_casal.gd` | A mensageira e o ferro da eira |
| `defesa_da_ponte.gd`, `linha.gd` | As duas linhas; `Linha` é uma: vagas, golpe junto, jeitos de abrir, recuo |
| `defesa_da_feira.gd` | Emboscadas, trecho falso e carros |
| `regente.gd` | Dá a vez aos eventos: um de cada vez, saco sem repetir, prazos só com sossego, Fome, rasto (ver Eventos do mundo) |
| `eventos/evento_do_mapa.gd` | Base de um evento: aviso, relógio, gente que vem, fim, save. `EventoDoMapa.ID` serve de destino no mapa |
| `eventos/transbordo.gd`, `nevoeiro_dos_rocadores.gd` | Um evento cada. Só regra |
| `textos_dos_eventos.gd` | Todo texto dos eventos |
| `mundo/cores_do_evento.gd` | Leva o evento à terra: pinta dois canais da mancha, anima a paleta e cobre o céu |
| `arte/sinais_do_evento.gd` | As covas do Transbordo e as luzes no chão |
| `interface/medidor_do_evento.gd`, `ponta_do_evento.gd` | Nome, relógio, nomes e Espanto no alto; a seta para quem está fora da zona |
| `interface/mesa.gd` | A mesa comum do Mapa, das Missões e das Ondas: onde cai a pintura e cada folha; em pé estica as folhas e continua a madeira até ao fim |
| `interface/metas.gd` (`dados/metas.json`) | As três metas de Missões, tiradas do estado da partida: `Metas.do_vale(jornada)` devolve sempre três, `Metas.cumprida(jornada, meta)` diz se já está feita. Nada vai no save |
| `interface/tela_das_missoes.gd` | A página: três folhas com o que fazer, o que dá e a barra; `quer_ir` leva um lugar, as Ondas, `Metas.TORMENTO` ou `Metas.ARVORE` |
| `interface/aviso_das_metas.gd` | O aviso da meta cumprida e da que entrou. Guarda-o até haver sossego: nunca em luta, nas Ondas ou com prêmio por escolher |
| `interface/tela_das_ondas.gd` | Entrada com a escolha do degrau, ofertas, baús e Tormentos, na mesa de `missoes.jpg` e `baus.jpg` |
| `interface/medidor_das_ondas.gd`, `faixa_da_onda.gd` | Onda, tempo e Almas no alto da tela; a frase grande que cala as outras |
| `textos_do_dobre.gd` | O que a barra da praça diz de quem a segura |
| `mosteiro.gd` | Aldara, Rui e o baú: onde ficam no pátio e em cada fortaleza vencida, a banca, a fala da visita |
| `habito.gd` | Do dano da última conquista tira o hábito, troca gente nos quarteirões livres e dá a frase |
| `mundo/caminho_de_estrada.gd` | Rota entre duas cidades pelos pontos da estrada, e pelo terreno até a praça |
| `noticias.gd` | O que os mortos contam, o que o mapa mostra, a frase da surpresa |
| `mundo/preparo.gd` | Depois do gerador, acha ferro, vagas das linhas, trechos e carros. Não gasta o sorteio dele: o vale é o mesmo |
| `lugares/atividade.gd` | Base das atividades do campo: chegar, usar, sair, esperar, chamar gente, dar por feito. Estados: livre, andando, fechada, feita |
| `lugares/atividade_*.gd` | Uma por tipo: covas, carvoaria, anta, ermida, arraial, pedreira, moinho |
| `lugares/atividades.gd` | Todas as da região: passo, botão, cerca, comporta, guardar |
| `lugares/ondas.gd` | As Ondas (`ondas.json`): fases, quem entra, Almas, ofertas e o que se deve. Não está em `todas`: a andar, as outras param. Os baús e a volta de quem cai são da `Jornada` |
| `heroi.gd`, `itens.gd` | Nível, pontos, peças e bolsa; todo número que cresce sai de `Heroi` |
| `ficha.gd` | Os números que a tela mostra (`numeros`) e o que muda ao vestir (`mudancas`): a mesma ficha feita duas vezes, com as contas da luta |
| `comando.gd` | O que é de um jogador: herói, corpo, contas, ordem de Avançar, alvo preferido. `Lutador.dono` liga o lacaio ao corpo |
| `poderes.gd` | Os poderes das Lendárias: onde cabem, a sorte e o número, o efeito pronto e o texto (ver Poderes) |
| `premios.gd` | As três Lendárias de uma cidade tomada e do baú das Ondas, e o poder de uma Lendária que cai |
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

### Gente comum em multidão (`arte/lote.gd`, `ator_de_lote.gd`, `assado.gd`, `multidao*.gdshader`)
- Quem não é elite nem chefe e está em `elenco.json` → `opcoes.<slug>.multidao` não tem ossos no jogo: um `Lote` (um MultiMesh por modelo e por palco) desenha todos numa vez. Elites, chefes, lacaios e o herói ficam com o corpo inteiro.
- **Um comando faz tudo:** `python3 estudio-jogos/multidao.py <jogo> [--tudo]`. Lê o modelo, corta-o para os triângulos pedidos, tira antes de cortar os triângulos que ninguém vê (a camada de baixo furava a de cima), assa as animações numa imagem (só as poses que fazem falta, com erro até 3 cm; o desenho liga uma à outra) e escreve em `projeto/multidao/`, que não vai para o git. `testar.py` e `exportar.py` chamam-no sozinhos quando o modelo ou a opção mudou.
- **Peso:** entre 0,18 e 0,25 MB por pessoa, contra 0,85 MB do corpo inteiro. As poses das cinco primeiras passaram de 1,29 para 0,44 MB.
- Opções: `sem` (ações que quem está na multidão nunca faz), `metal` (quanto o metal escurece; 0,8 sem dizer nada), `triangulos` (corte automático), `a_mao` (o commit do Estúdio de Personagens de onde vem o modelo feito à mão), `so` (o corpo inteiro nunca aparece, por isso não vai no pacote), `pontos` (ossos que o jogo precisa de saber onde estão, como `sec_arma` para a flecha).
- `AtorDeLote` tem um `AnimationPlayer` a sério, com animações sem faixas: contam só o tempo e o laço. Impacto, velocidade e fim do gesto são os mesmos do `Ator`.
- Quem precisa do lugar de um osso chama `ator.osso_em(nome)`, que serve para os dois; nunca o esqueleto. A cor do estado é `ator.tom`, o clarão é `clarear(forca, segundos)`.
- **A tinta (`tom` da ficha) só pega na roupa.** A transparência da imagem de cor é a máscara, feita por `cozer.py`: 1 onde é roupa, quase 0 em pele, cabelo, chapéu, calçado e ferramenta (sai dos ossos, e da cor das mãos em braço e perna). Nunca zero: a compressão deita fora a cor dos pontos de todo transparentes.
- A cor entra no `Lote` **sem** `srgb_to_linear()`: no modo Compatibility a cor de uma figura e a de um material valem o mesmo. Convertida, saía quase preta e esverdeada.
- O metal vai escurecido na imagem, porque a multidão não tem reflexo.
- **Conferir a cor:** roteiro `multidao` (cena `testes/vitrine.tscn`), corpo inteiro ao lado da multidão em quatro poses. Falha acima de 14 em 255 sem tinta, 2 na cara, 6 na roupa. Tipo novo entra sozinho. Prancha: `horda/fotos/multidao-cores.jpg`.
- `Lote` e `AtorDeLote` não se citam (vazariam ao sair): quem os junta é `Campones`.

### Um golpe em muita gente
- `Frade.ferir_a_todos(alvos, quanto, elemento, com, critico, depois, certo)` é a única porta: um sorteio do crítico para todos, e `depois(alvo, tirou)` põe o estado e o empurrão. Golpe em área novo passa por aqui.
- Entre `Conta.abrir()` e `Conta.largar()`, uma soma do herói (`fontes`, `soma`, `golpe_em`, `habilidade_em`) faz-se uma vez. Campo novo que mude de um alvo para o outro tem de entrar na chave (`Comando._no_alvo`); o que mude o herói a meio chama `Conta.esquecer()`.
- `Heroi.ganhar_xp` só emite `mudou` ao subir de nível. A barra de experiência ouve `xp_ganha`.
- `testes/medir_golpe.tscn` mede o custo de um golpe em 20 e em 40 pessoas com o jogo inteiro a ouvir.

### A horda (`horda.json`; `jogo/horda.gd`, `ritmo_da_horda.gd`, `bando.gd`, `vez.gd`)
- **Quem manda no quê:** `Bando` = um grupo (quem são, onde estão, de onde entram). `Horda` = o que é de vários grupos: teto, acordar em cadeia, anéis, gente do mato. `Vez` = quem bate agora. A `Jornada` dá o passo à `Horda`; `Luta`, `Palco`, `Bando` e `Campones` nunca a citam (vazaria ao sair).
- **Teto de vivos:** `Jornada.teto_de_vivos()` = 40, 24 ou 14, e num evento ou atividade 60, 32 ou 18 (`tetos`). Começa em 24.
- **Ritmo automático** (`RitmoDaHorda`): mede o tempo de relógio entre desenhos com a cena cheia. Abaixo de 29 por segundo durante 3 s, pede para descer; acima de 45 durante 6 s, para subir. **Preso a 30** (poupança de bateria) e firme por 12 s, também tenta subir; se falhar, volta e espera o dobro. Só muda com 3 s de sossego: nada some nem entra no meio da luta. Janela com pausa não conta.
- **Receitas** (`receitas`): troca, ceifa, matilha, feira, milícia, romaria e carroça. Cada uma diz quantos são e os papéis: `escudo` por fora, `fraco` no meio, `atira`, `cura` e `manda` por dentro (`papeis.raio_m`). Tipo que ainda não aparece nesta força dá o lugar (`troca`). O sorteio sai do id do posto e da força: o mesmo posto tem a mesma gente até a força mudar.
- **Postos** (`campo`; `Regiao._postos`): 24, os 6 de sempre e 18 novos, com sorteio próprio para o vale e o mapa ficarem como estavam. Os da estrada, e as rondas, têm outro bando do outro lado (`posto_Nb`), e um em cada três tem um terceiro (`c`).
- **Força do campo** (`Jornada.forca_do_campo`; `defesas.json`, `aperto.campo.forca_por_distancia_m`): conquistas, mais o que diz a distância a São Romão.
- **Acordar em cadeia** (`acordar`): bando que acorda chama até 2 vizinhos a menos de 13 m, 0,8 s depois. Chefe, onda do dobre, linha, emboscada e o Casal (lá quem chama é o ferro; `defesas.json`, `chama_vizinhos`) ficam de fora.
- **Ondas** (`ondas`): sem portas por perto, quem falta entra 6 de cada vez, a 12,5 m, cada onda 110° para o lado da anterior.
- **Gente do mato** (`mato`): fora da estrada, 6,5 s a andar sem luta e o mato mexe; 1 s depois vêm 6 a 8, da frente. Não vem com pouca vida, perto da base, de um bando ou de um prêmio por pegar.
- **A vez** (`vez`): quantos batem no herói ao mesmo tempo cresce devagar com os vivos (4, 5, 6, 8). Mais: no máximo 2 golpes grandes e 2 atiradores.
- **O prêmio não cresce com a gente:** `Bando.repartir_o_premio(n)`; o enxame das vilas, o Transbordo e a Fome também contam por `premio_vezes`. A parte `premio.no_fim` (experiência, ouro, peça) fica na `conta` do bando, que os seus `Campones` partilham, e `Despojos._fechar_a_conta` paga-a na última queda. Elite, Capataz e chefe pagam à parte. O resto da divisão da experiência guarda-se em `Heroi`: nada se perde a arredondar.
- **Teto por golpe** (`combate.json`, `por_golpe`; `Comando.cabe_no_golpe(o_que, quanto, de)`): mana, vida roubada e efeitos "ao abater". A conta abre em cada golpe e fecha após `janela_s`. Fonte nova de mana ou vida por golpe passa por aqui.
- **Lacaio a erguer-se não apanha** (`Lacaio._medir`): um golpe cortava-lhe o gesto e ele ficava para sempre por levantar, a ocupar uma conta; o dobre não andava.
- **Onda do dobre e gente que o chefe chama** (`mundo.json`, `dobre`): `onda` = quantos vêm, `onda_vale` = quantos valem de prémio.
- **Corpo que não se ergue:** `"ergue": false` na ficha do inimigo (`rpg.json`; hoje, o lobo). `Palco.corpo_perto(..., true)` procura só os que se erguem.
- **Câmera** (`regras.json`, `camera.horda`): com 24 a lutar em volta afasta-se 13%, sobe 3 graus e põe-no a meio da tela, em 2,5 s; volta abaixo de 14. No celular, de 108 lugares à volta dele, os fora da tela ou atrás de botão passam de 17 para 5. `horda/fotos/camera-antes-depois.jpg`.
- **Rezadeira** (`jeito_rezadeira.gd`, da força 2 em diante): atrás dos seus; com feridos por perto cura-os, senão solta um lacaio. As duas rezas têm roda no chão e param com qualquer dano. **Capataz** (`jeito_capataz.gd`): manda de trás; se cai, os que o ouviam param um instante.
- **Sinais:** `onda_entrou`, `mato_mexeu`, `cura_anunciada`, `curou`, `bando_sem_mando`.
- **Medir:** `testes/medir_horda.tscn` com `-- --custo`, `-- --alvos`, ou nada (tempo até haver luta fora da estrada). Robô: `prova("horda", posto, teto, quantos bandos)`, `prova("com_conquistas", n)`, `montar_pior_quadro(lugar, vivos)`; fotos no roteiro `hordas`.

### Elites de bando (`elites.json`; `jogo/elites.gd`, `arte/elites_a_vista.gd`)
- **Nas vilas** (`vilas`; `Conquista._por_elites`): uma por quarteirão, nos primeiros tantos, no bando solto com mais gente. Nunca em linha nem emboscada (`Bando.aceita_elite`).
- **Vida por força** (`chefia.vida_vezes`, lista): dura mais em Pedralva. `pausa_por_forca` (`mundo.json`, `dificuldade`) encurta a espera entre golpes de toda a gente, nunca o aviso.
- `Elites.ha(posto, força)` e `sortear` saem do nome do posto: o mesmo bando traz sempre a mesma. Quem a põe é `Bando.trazer_elite`; quem muda os números, `Campones.virar_elite(poderes)`. Continua na multidão, maior: não pede corpo inteiro.
- `Elites` (é da `Luta`) guarda o que está no chão: `areas` (brasa, estouro) e `muros`, que o terreno trata como parede (`TerrenoMundo.estacas`). `limpar()` ao mudar de lugar ou acabar a luta. O laço reparte dentro de `Campones._medir`.
- **Poder novo:** uma entrada em `poderes` com `de` (o nome), `primeiro_s`, `recarga_s`; um ramo em `Elites._usar`; a frase em `conselhos.gd`. `sequito` = a versão dos seus.
- Nome e vida por cima: `numeros.gd`. Só a mais perto mostra o nome, e nunca por cima de uma frase do jogo (`tapado`).
- **Sinais:** `elite_chegou`, `area_anunciada`, `area_rebentou`, `areas_apagadas`, `muro_anunciado`, `muro_subiu`, `elo_mudou`.
- **Ver:** `prova("elite", "brasa,muro", receita, tipo)`, `prova("elite_cai")`, `prova("pecas_no_chao")` (uma de cada raridade); roteiro `elites`.
- **Medido e afinado em 2026-12-27:** a tabela está em `revisao/d4/mapa.md`, "Equilíbrio da horda".
- **A queda por raridade:** a luz está em `PecaNoChao.LUZ`, o som em `SonsDoJogo.DA_QUEDA`; a Lendária no chão fica no minimapa.

## Dados
`classes/necromante.json` (tudo da classe), `armas.json` (golpe por tipo de arma), `combate.json` (a conta), `efeitos.json` (vocabulário dos efeitos),
`regras.json` (luta básica), `rpg.json` (níveis, peças, inimigos), `mundo.json` (cidades, força, corrupção), `defesas.json` (as três defesas, notícia, dobre), `locais.json`, `familias.json` (nome, visual e linha fixa das armas), `pecas.json` (linhas, faixas, raridades e a ordem da ficha; **gerado** do livro).
A chave `_leia` explica as unidades. Posição = `(x, 0, -avanco)`.

### Dono
Nada em `jogo/` procura "o" herói. `Palco.meu` é o comando deste aparelho, e só `palco`, `partida`, `jornada`, `controle` e `despojos` o citam
(`teste_dono.gd` lê os arquivos e acusa quem fugir). Os outros perguntam `comando_de(quem)`, `heroi_perto(ponto)`, `lacaios_de(quem)`, `e_heroi(quem)`.
Corpo em uso tem `dono`. Sinal que é da tela só sai do herói deste aparelho (`Frade._neste_aparelho`).

### Classe, arma e gesto
- Classe nova = um arquivo em `dados/classes/`. `espacos`: quatro, na ordem das teclas; `escondido` = lugar guardado que a tela não mostra; `ultimate` à parte.
- Habilidade: `faz` é o verbo que o código conhece (`mandar_avancar`, `estalar_corpo`, `erguer_cortejo`); `por_grau` são os números; `elemento` vazio = osso.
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
Ordem: perigo, evento, lugar, conselho. `Voz` guarda os pedidos e diz de quem é a vez; `Hud._falar` só mostra o novo depois de o anterior sumir. Pedido que espera demais vence.
| Quem pede | Como | Espera no máximo |
|---|---|---|
| O que importa neste instante da luta (`NA_HORA`; `Conselhos.NA_LUTA`) | `Eventos.perigo` | 2 s |
| Evento: uma linha (o grande diz o nome e depois o prazo) | `hud.dizer_do_evento` | 5 s |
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
- Cai qualquer Poder nos 10 abaixo do teto, que é do **nível do herói e da dificuldade**, e não das cidades (`quedas.poder_por_nivel.<dificuldade>.queda`); o prêmio da cidade é certo (`.premio`). A tabela está no livro (`equipamentos.md`) e `copiar_do_livro.py --conferir` compara as duas. Quantas cidades tomou só decide que armaduras já podem cair. Poder, família e elemento saem de `_a_parte`: **não gastam o sorteio** da luta.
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
- **O primeiro prêmio ensina:** `Despojos.ensina()` diz se o prêmio à espera ensina, e `ficar_com` põe no Livro os poderes das recusadas, com a sorte mostrada. Vale uma vez por herói: a marca é `Heroi.livro_ensinado`, no save (sem ela, falso: jogo já salvo aprende no próximo prêmio, seja qual for a cidade, ou na primeira escolha em dívida; com o vale todo tomado e nada por escolher, `ensinar_a_quem_ja_passou` dá dois ao abrir). O cajado de brasa ou geada não ensina nem gasta a marca. Desliga-se em `lendarios.json`, `cidade.primeira_ensina_as_outras`.
- **Rui abre uma vez em Gravar:** `Conselhos.de_gravar()` pergunta a `Oficina.primeira_gravacao(heroi)`, que dá a peça sem poder (a vestida de mais Poder primeiro) e o poder do Livro que serve à barra, se houver com que pagar; `TelaDoRui.guiar(peça, poder)` deixa os dois escolhidos. O conselho visto chama-se `gravar`. Linha paga e por escolher vem antes; quem já gravou sozinho não o vê.
- Prêmio de cidade: `Premios.da_cidade`. Cidade tomada antes de haver Lendárias fica em `Heroi.a_escolher`, e o Santuário do mosteiro mostra **Prêmio**.
- Rara ou Lendária que fica no chão a mais de `longe_m`, ou apanhada com a bolsa cheia, vai para o baú (`rpg.json`, `quedas`; sinal `foram_para_o_bau`).

### Ofício de trevas, a Ultimate (`classes/necromante.json` → `habilidades.oficio_de_trevas`; escolhas em `arvore_livre.json`)
- `Heroi.ultimate()` diz a escrita na Árvore (aba Brasa); não ocupa espaço da barra. Tecla R, botão `Trevas`.
- `Frade` acende no segundo do efeito do gesto; `Comando.trevas` conta, `Luta` fere. Sinais, por ordem: `trevas_acenderam`, `vela_apagou` (7), `trevas_calaram`, `trevas_estrondo`, `trevas_acabaram(fim)`. Morrer ou viajar larga-as.
- Teto por alvo e por uso: `teto_por_uso_pct` (chefe 20, forte 60), sobre o dano todo, contas do herói incluídas (`Trevas.cabe`). Quem não tem arma nunca entra.
- A recarga começa depois da última vela, nada a encurta, e vai no save (`recarga_da_ultimate`).
- O meio segundo de silêncio é `Som.silencio(s)`; o abanão, `regras.json` → `camera.tremor_do_estrondo`. Velas e luz saem na malha única de `elementos_a_vista.gd`: um desenho.

### A Besta do Ossário, a segunda Suprema (`habilidades.ossario_aberto`; `regras.json` → `besta`; `jogo/besta.gd`)
- `Besta extends Lutador`, equipe `frade`, em `Comando.besta` e **fora de `Palco.lacaios`**. `Palco.mortos()` = lacaios + bestas: é a lista em que a vila escolhe em quem bate. Quem só manda, cura ou separa lacaios continua em `lacaios`.
- Gestos: `spawn` 1,5 s, depois `stomp` a partir de 2,533 s (`Ator.saltar_para`), acertos a 0,70 e 2,20 s do ciclo de 3 s: sete pisões, de 2,67 a 11,67 s. Os tempos vêm do `animacao.md` dela; `teste_besta.gd` confere os clipes.
- O dano é da `Luta` (`besta_pisou`, `besta_desabou`), por `_em_volta_de`: quem foge nunca leva. Teto por uso em chefe e forte: `TetoPorUso`, o mesmo do Ofício.
- **Rugido** (`ruge_m` 8, `ruge_s` 3): no urro do `spawn`, a 1,0 s, e com o primeiro pisão depois de meio do tempo. `Luta.besta_rugiu` chama `Campones.provocar(s, ela)`: comum e elite larga quem ia atacar e vai a ela (`quem_o_chama()`); golpe já no ar acaba; o chefe não ouve. Enquanto vale, cabem 12 em volta dela (`atacantes_a_rugir`). Jeito novo que escolha o alvo sozinho tem de perguntar por `quem_o_chama()`. O segundo rugido não tem gesto próprio.
- Ocupa 3 lugares: os lacaios que saem ficam em `Besta.guardados` e voltam com a vida que tinham. `contas()` e o save contam-nos, com os de elite e os emprestados; a Besta em si não se grava, e a recarga volta inteira.
- **Uma só Suprema:** `Classe.supremas()`, `Classe.e_suprema(id)`; `Frade.ultimate()` é a que ele tem na árvore. Escrever a outra devolve todos os pontos e passa a recarga em curso. A recarga começa quando a Besta cai (`Comando.suprema_em_curso`).
- Fica pontilhada só com o Venâncio atrás dela. A pisar, o corpo desenhado fica a 30° ou mais de estar de lado para a câmara; a regra não sabe.
- Eventos: `besta_ergueu`, `besta_rugiu`, `besta_tremeu`, `besta_pisou`, `besta_caiu`, `besta_desabou`. Robô: `pisadas` e `rugidos` (-1 sem Besta), `suprema_dele`. Roteiro `besta.json`.

### A Varinha e as posturas (`armas.json` → `varinha`; `posturas.json`; `jogo/tiro_da_varinha.gd`)
- Tiro que persegue quem ele mirou; o quarto da série atravessa a fila. Sai de `ponta` (no osso da mão) aos 0,15 s. A atirar anda a 55%. O quarto empurra 1,2 m: é o que a deixa ficar longe.
- `posturas.json`, por peça na mão: que ciclos ela troca (`_light`), a partir de que osso o gesto toca por cima, quanto o tronco vira para o lado dos pés, e o terço como pêndulo (`pendente`). Quem o aplica é `Ator`; peça sem postura fica como antes.
- Eventos: `tiro_saiu`, `tiro_pegou`. Robô: `tiros`, `tiro_no_ar`, `dar_arma varinha`. Folha de fotos de perto: `testes/de_perto.tscn` (`os_dois=1` = o Venâncio com a Besta).

### Sopro, Vela posta e Apagar (`classes/necromante.json` → `habilidades`; graus e escolhas em `arvore_livre.json`)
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

### A árvore livre (`arvore_livre.json`, `jogo/arvore.gd`; a especificação é `revisao/arvore-livre.md`)
- 13 habilidades, 91 escolhas (7 por habilidade, em 3 ramos), 3 Especializações. O jogador monta a build sozinho: no jogo não há build pronta. As quatro árvores de `testes/arvores_de_piloto.json` só servem para medir.
- **Formato:** `itens.<habilidade>` = `{tipo, grupo, abre, gratis, graus: {campo: [6 valores]}, ramos: {ajuste_1|ajuste_2|transformacao: {abre, escolhas: [{id, texto, muda}]}}}`. O 6º valor só se alcança com peça (`grau_<habilidade>`). `especializacoes.<id>` = `{familia, muda}`. `regras`: pontos por nível, espaços da barra, uma escolha por ramo, área (4 levam tudo, os outros 10%).
- **`muda`:** `x_vezes` multiplica o campo x da habilidade, `x_mais` soma, o resto troca ou é regra nova que o verbo lê. As trocas entram primeiro, depois somas e vezes (`Frade._variar`), para nenhum ajuste ficar inútil ao lado de uma transformação.
- `Heroi.nos` = {id: grau}. `falta_para(id, pode_refazer)` devolve o que falta ("" = pode); `escrever`, `tirar_grau`, `raspar`, `provar`, `levar`. Escrever outra escolha do mesmo ramo troca e devolve o ponto. Tudo grátis fora da luta (`Jornada.pode_refazer()`).
- `Heroi.muda(id)` = os números de uma escolha escrita, ou {} se não a tem: é a pergunta que a luta faz. `Frade.regra_de(habilidade)` já traz graus, escolhas, peças e Especialização; a parte da árvore guarda-se em `_regras_da_arvore` até os nós mudarem. Quem usa a habilidade lê dali.
- **Medidas que o texto diz e o `muda` não traz:** `combate.json` → `escolhas`.
- **`Comando.valeu(id)`** conta as vezes que cada escolha fez efeito (`valeram`; `<id>.usada` = a habilidade saiu com ela). É por aí que `medir_jornada.py` diz o que o piloto não sentiu.
- **Corrente do livro:** `Luta.primeiro_da_corrente` (quem está travado; senão o mais perto no cone, com linha livre), `soltar_corrente`, `_passo_das_correntes` (um salto a cada 0,06 s). Elemento `raio`: não põe estado. Desenho: forma 14.
- **Pira:** o Estalar gasta um segundo corpo a até 4 m, com 30% do dano; quem anda com ela tem até 4 lacaios. Sem Estalar na barra não faz nada, e o nó di-lo. Todos os estouros a mais (segundo corpo, estouro duplo, cadeia) gastam do mesmo teto de 4 por segundo.
- **Quem foge desarmado** nunca é atingido: todo efeito novo passa por `_em_volta_de` ou `na_luta()`. `teste_corrente.gd` prova-o.
- **Eventos novos:** `corrente_saltou(de, em)`, `vela_acendeu(onde, raio, elemento)`; `sopro_saiu` e `vela_atirou` ganharam o elemento.
- **Testes:** `teste_escolhas.gd` tem uma medida `m_<id>` por escolha e o que ela dá [sem, com]: escolha nova sem medida falha. `teste_arvore.gd`, `teste_graus.gd`, `teste_corrente.gd`.
- **Corpos como munição:** Estalar (`Luta.estalar_corpo`) gasta o corpo que apanha mais gente a até 12 m, sem mana; a Cova antiga puxa gente (`_puxar_para`, sinal `cova_puxou`) e deixa um corpo. Até 16 no chão (`regras.json`, `limites.corpos_no_chao`).
- **Mira que procura o grupo** (`Frade._mirar_golpe`, `regras.json` → `mira`): nos golpes que saem de longe e nas habilidades de área, cada pessoa a mais que o golpe apanharia vale 1,2 m de distância. De perto, bate no mais perto.
- **Alvos por golpe, medidos com o piloto** (`medir_jornada.py`, 16 jornadas CVP; "em grupo" = 4 ou mais a até 8 m). Normal: 1,43 → 1,51, em grupo 2,03 → 2,11; o golpe do Cajado 1,31 → 1,50, em grupo 1,76 → 2,28. Difícil: 1,41 → 1,52. **Com as hordas (8 jornadas CVP): 2,08, em grupo 2,99, com 4,5 pessoas a até 8 m.** Com a cena sempre cheia (`medir_horda --alvos`): Báculo 4,1 com 24 vivos e 4,3 com 40; Tenebrário 4,5 e 5,0; Pá 1,4 e 1,3 (bate em 3 no máximo, e num arco estreito).
- **Um impacto por golpe** (`efeitos.gd`): a pausa e o tremor contam uma vez, haja quantos alvos houver.
- **Grupos cheios** (`Bando.engrossar`, `rpg.json` → `composicao_por_forca._por_grupo.enxame.ate_por_n`): gente fraca a mais num grupo, que reparte o prêmio dos comuns (`premio_vezes`): o ouro, a experiência e as quedas do grupo não mudam. O teto em cena é `Palco.teto_de_vivos()`.
- **Botão do Estalar:** mostra quantos corpos estão ao alcance (`Eventos.corpos_a_mao`, só quando muda).
- **Barra de cambalear:** `Estados.quanto_da_barra()`, desenhada em `barra_do_chefe.gd`.
- Procissão: `luta.gd` ergue sozinha. Pira: o estouro do `estalar_corpo` é de fogo. Mão Fria: `Frade.lanca()` e `lamina_fria.gd`.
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
- **Efeitos: dois desenhos para tudo.** `arte/elementos_a_vista.gd` (quadros transparentes, 420 no máximo, `elementos.gdshader`) e `arte/cristais_a_vista.gd` (cristais e ossos opacos, 360, `cristal.gdshader`). A forma vai em `INSTANCE_CUSTOM.x`; a lista está nas constantes de `ElementosAVista` e `HabilidadesAVista`. Forma nova: um ramo no sombreador e uma linha em `ensaiar`, que a aquece.
- `arte/pancadas_a_vista.gd`: o que nasce e se apaga sozinho. `soltar(que, onde, com)`; os sinais entram por `efeitos.gd` (`QUE_SALTA`).
- **Golpe em camadas** (`dados/golpes_a_vista.json`; `arte/arco_do_golpe.gd` para o que varre, `elementos_a_vista.gd` para o que voa). Todas as armas o têm, pelo `a_vista` em `armas.json`. Nada no código sabe de classe nem de arma.
  - **Arma que varre:** `"a_vista": {"forma", "tinta", "lamina": {osso, em}, "sentidos": {gesto: 1 ou -1}}`. Arma que atira: só `forma` (de `tiros`) e `tinta`. A Mão Fria e o sopro das sete velas têm o aspecto deles: aí fica a fita (`Rastro`).
  - `formas` traz o peso (forças, tempos, lascas, pó, clarão); `tintas`, a cor. Com elemento, a cor é a do elemento; sem ele, a `tinta` da arma (`osso`, `ferro`, `alma`). Elemento novo precisa de uma tinta: o teste acusa.
  - O alcance e a abertura são os do golpe. A cabeça do arco é a ponta da lâmina; onde ela para antes, o arco acaba de varrer sozinho em `depois_s`. No quadro do dano acende-se a beira toda, e o arco fica onde feriu.
  - **As quatro de hoje:** Pá = `pancada`: `cai` (vem de cima, numa fita de face para a câmara) e `no_chao` (racha, torrões, pó, tremor e o som `golpe_no_chao`, acerte ou não). Tenebrário = `velas`: arco de brasa e sete `chamas` que ficam no ar e se apagam pela ordem. Cajado = `bola` (rasto escuro; `estoura` corre rente ao chão para o meio ficar livre) e `cabo`. Varinha = `lasca`; a quarta é maior.
  - **Ao mesmo tempo que o dano:** o arco lê `falta_para_o_impacto()` depois da física, e solta `bateu`. O som do ar sai com `golpe_varreu`, quando a lâmina corre.
  - **Em quem apanha** (`em_quem_apanha`): `marca`, em três `jeitos` (corte, baque, espeta), com lascas e um sinal do elemento, e clarão no corpo de 0,14 durante 0,05 s. É o mesmo caminho para o herói, os lacaios e as habilidades; não há estrela nem figura tapada. O clarão em estrela só fica, apagado, em quem joga quando é ferido.
  - Os avisos deles pintam-se por cima (prioridade 4). Dois arcos em rodízio; os dois no ensaio. As formas novas são peças dos dois desenhos que já havia: nenhum sombreador a mais.
  - **Armadilha:** em `ElementosAVista._pousar`, força 0 quer dizer "não desenhar". Nas rachas a força é o calor: nunca a deixar chegar a zero enquanto se devem ver.
  - **Ver um golpe:** `testes/golpe_forte/filmar.tscn`, quadro a quadro (`familia`, `elemento`, `lugar=longe`, `cheia=40`, `avisos=1`, `de=lacaio`); `ponta=1` diz por onde anda a ponta, para escolher os `sentidos`. Fotos: `interface/construido/golpe-<arma>.jpg`.
  - **A Foice ainda não está no jogo** (nem modelo, nem `scythe_spin`, nem linha em `armas.json`). O golpe dela está em `testes/golpe_forte/foice.json`, com os números do livro; para a ver, clone à parte e `preparar.py`.
  - Provas: `teste_golpe_a_vista.gd`; primeira vez na web: `medir_primeiro_uso.py --so varre --uma-vez`.
- **Habilidades em camadas** (`arte/feitos_a_vista.gd`; a ficha da classe, `a_vista`, com os mesmos nomes de `sons`). Cada acontecimento pede uma `forma`, uma `materia` e um `lume`; o raio e o sítio vêm da habilidade. Classe nova: escreve o seu `a_vista`, sem código. Sem ele, quem fere em volta mostra uma roda de ferro.
  - **Formas:** `lanca` e `sai` (Estilhaço), `raio` (Corrente), `espinhos` (Estalar, pisão da Besta), `poco` (Erguer, Cova), `levanta` (Cortejo, Ossário), `corrida` (Avançar), `crava` e `voo` (Vela posta), `recolhe` (Apagar), `roda` (cada vela do Ofício). O Sopro é de `habilidades_a_vista.gd` e o estrondo do Ofício de `trevas_a_vista.gd` (`NEGRO`: língua escura que só arde na beira).
  - **Receita:** vulto escuro com forma própria, beira clara fina, pedaços sólidos, marca no chão que se apaga. Sem clarão: a luz falsa dura menos de 0,3 s. Serve em chão claro (lê-se o escuro) e em chão escuro (lê-se a beira).
  - **Fita:** `FeitosAVista.fita(altas, de, ate, largura, RASTO, RAIO ou FIO, ...)` põe uma peça comprida virada à câmara; o 8.º valor da peça é a base dela.
  - **Ossos:** `CristaisAVista.osso(tipo, onde, rumo, para, comprido, grosso, curva)`. É uma malha só (um tubo de 20 anéis) que o sombreador molda em `COSTELA`, `COMPRIDO` ou `DEDO`: curva contínua, cabeça redonda, sombra onde sai da terra. Cabem 140, num desenho a mais só enquanto há ossos. Pouca peça e grande lê-se melhor do que um monte de lascas; `pares` e `coroa` (costelas), `mao` e `bracos` escolhem-se na ficha.
  - **Escurecer o mundo:** `LumesNoMundo.escurecer` é uma luz de força negativa. Não põe folha nenhuma por cima da tela; é o silêncio antes do estrondo do Ofício (`TrevasAVista.ESCURO`).
  - **Ruído nas chamas e nas fitas:** `nevoa` é fina. Acima de uns 0,08 por metro, ou a andar depressa, a chama vira recorte e a fita vira raio. Fita quer senos.
  - **Bancada:** `testes/golpe_forte/bancada.tscn` mostra um efeito só, meio chão claro e meio escuro, em segundos (`que=cova quadros=64 pasta=...`). O jogo inteiro: `filmar.tscn` (`de=<habilidade>`, `corpos`, `mortos`, `arde=1`).
  - Provas: `teste_feitos_a_vista.gd`.
- `arte/lumes_no_mundo.gd`: luz falsa, as quatro mais fortes, somadas nos sombreadores do mundo e da gente (`lume`, `lume_cor`). Não são luzes da Godot.
- Estado na pele da gente: `AtorDeLote.estado` (1 arde, 2 gelado, 3 com frio) vai na transparência da cor da instância, `2 x estado + clarão`.
- O que voa (`efeitos_que_voam`) é um `Node3D` vazio com `que` e `cor`: quem o desenha é a malha única.
- Tipos de arma em `armas.json` (cajado, pá). A pá usa o gesto `shovel_smash`.

### Conta
`combate.json` diz as partes, a ordem e os tetos. Dentro de uma parte as fontes somam; entre partes multiplicam; do mesmo `tipo` vale só a maior.
Cada fonte é `Conta.fonte(de, pct, tipo)`, e `de` diz em que parte cai. Avançar multiplica à parte até a árvore entrar.
Tetos (`tetos.campos`): o dano recebido nunca desce mais de 25%. Atributos existem, parados em 10: em 10 não mudam nada. Pelas passivas da Árvore sozinhas, 15% (`tetos.da_arvore`). `teste_conta.gd` compara 200 heróis sorteados com a conta antiga, inteiro a inteiro.

### Dificuldade (`dificuldade.json`, `jogo/dificuldade.gd`)
- Uma linha por dificuldade. `espera_da_investida` (0,5 no Difícil) é o que aperta quem luta de longe: mais vida e dano só castigavam quem luta de perto. Difícil medido, mortes por vale: sem build 0,5; fogueira 0,4; coveiro 1,0. Normal, iniciante: 0,2. Tudo multiplica o Normal, que é o `mundo.json` como está. 
- **Tormentos 1 a 3** são linhas com `pede: {degrau}`; os números vêm de `livro/dados/comum/jogo/tormento.json` e `copiar_do_livro.py` compara. `Dificuldade.aberta(id, degrau)`, `proxima`, `maior_tormento` e `que_vale` respondem pelo degrau (`Heroi.degrau_aberto`), nunca por um campo gravado: não há como abrir um por engano. `Heroi.tormento_aberto` só diz quantos já foram anunciados (`principal.gd`, `_avisar_do_tormento`: uma vez, fora da luta).
  - `poder` {teto, ao_menos} e `chances` valem no que cai, prêmio e banca (`Itens.teto_da_queda`, `chances`). O Ferreiro usa `Oficina.teto(heroi)`: o maior aberto, ligado ou não.
  - `nivel_previsto`: `Campones.vida_prevista(força, medida)` usa o maior entre o do lugar e o da dificuldade.
  - **Nas Ondas** a dificuldade do mundo não entra. `Dificuldade.do_degrau(d)` é a faixa: dela vêm experiência, ouro, Poder, raridade e a vida prevista; vida e dano continuam a ser só os do degrau.
  - Telas: `TelaDasOndas` modo `TORMENTOS` (da entrada, de Missões ou do aviso; `Voltar` regressa a quem a abriu), Opções (segundo seletor, só com as Ondas abertas: os abertos e o próximo trancado) e a folha `tormento` em Missões. Os textos saem dos números, em `interface/textos_da_dificuldade.gd`.
  - Medir: `testes/medir_tormento.tscn -- --dificuldade=tormento_2 --minutos=20 [--dano= --teto= --atacam= --poder= --gente= --vivos=40]` joga o campo do vale tomado; `--carreira=30 --nivel=13 --degrau=4` leva um herói das Ondas ao campo e outra vez, e diz os minutos de cada nível. Ver: `abrir_tormentos()`, `prova("degraus", n, true)` (com aviso); roteiros `tormento` e `tormento-peso`. Sem luta: `testes/medir_baus.tscn -- [--vezes=100]` diz em quantos de cada 100 baús vem peça melhor que a vestida.
- **Mais gente no campo:** `dificuldade.json`, `gente_no_campo` (1,25 / 1,4 / 1,55) multiplica os bandos, quem vem atrás e a horda do mato, sempre com o prêmio repartido pela mesma conta. O que não cabe nos 40 vivos espera e entra quando o bando cai a `segunda_leva_a` (`horda.json`, 0,5).
- **Memória do 3D:** `MundoCoberto.cobrir(v)` / `descobrir(v, escala)` é a única maneira de tapar o mundo: `disable_3d` sozinho não solta nada, só com a escala a 0,1. `Folhas.virar()` solta a pintura da página anterior. Com o robô a correr, `RitmoDaHorda.travado` prende a nitidez, para a medida não depender da máquina. Roteiro `memoria`; passo `memoria(rótulo)` da prova falha acima de 155 MB; `volta_do_mundo()` compara a imagem antes e depois de tapar.
- `Jornada.trocar_dificuldade(id)` é a única porta, e recusa o que está fechado. Vale já para quem dorme e para quem ainda vem; quem luta fica como nasceu. Em luta de chefe fica em `dificuldade_pedida` e entra quando ela acaba.
- `Campones.medir()` refaz vida e dano a partir de `_base` (o Normal): trocar e voltar dá exatamente os mesmos números. O limite do golpe aplica-se primeiro no Normal, depois a dificuldade, depois o limite dela (`teto_do_golpe_pct`).
- **Nada muda sozinho.** Saíram `folga`, `alivio`, `cabo_na_folga` e o que contava mortes para aliviar. A cidade tem sempre a mesma gente, e os especiais batem x1,5 da primeira cidade em diante (`defesas.json`, `aperto.especiais`).
- Segunda queda no mesmo lugar, menos no Fácil, oferece a linha de cima: `Eventos.dificuldade_oferecida`, uma vez por lugar (`quedas_em`, `ofertas`, no save; limpos na troca).
- Medida (16 vales CVP cada, mortes por vale). Fácil iniciante 0,0; Normal mediano 0,0. Difícil mediano: sem build 0,19; fogueira 0,25; fila gelada 0,56; coveiro 0,94.
  Tentado e desfeito: vida 1,5, dano 1,5, mais um atacante, poção em 40 s, limite 68. Deu 0,19, 0,50, 0,31 e 2,81: aperta quem luta de perto e quase não toca em quem luta de longe.
- Save: `dificuldade` no mundo. Sem ela, ou com uma que não existe: Normal. Com um Tormento por abrir: Difícil.

### Opções (`opcoes.json`, `interface/opcoes.gd`; guardadas em `user://opcoes.json`)
- `Opcoes.por(nome, valor)` muda, avisa (`mudou`) e grava; `principal.gd` aplica (`_aplicar_opcao`). Regra de jogo não lê `Opcoes`. Opção nova: uma linha em `opcoes.json`, o lugar em `DEITADA` e `EM_PE` de `tela_de_opcoes.gd` e um caso em `_aplicar_opcao`.
- Lado e tamanho: `Hud.por_botoes(lado, tamanho)` espelha o arco, o Uso e o polegar de andar (`Direcional.a_direita`). O piloto do robô só joga com os botões à direita.
- **Letra mínima:** `Estilo.MENOR` (20). Texto que não cabe rola: `Rolo` (`interface/rolo.gd`; o conteúdo vai em `dentro`, o botão "Ver mais" aparece só quando sobra). Botão dentro de um `Rolo` responde ao levantar o dedo. No prêmio, o que não cabe no cartão lê-se em "Ver tudo". `teste_opcoes.gd` percorre todas as telas com a peça mais comprida.
- **Estrondo do Ofício:** `TrevasAVista._do_estrondo` calcula tudo do tempo desde a última vela e desenha no `MultiMesh` do `ElementosAVista` (nenhum desenho a mais; até 144 peças). `Conselhos` cala-se enquanto `Frade.faz_o_oficio()` e 1 s depois.
- **Letra maior:** `Estilo.letra`. Rótulo sai de `Estilo.rotulo`; botão, de `FichaDoHeroi.botao` ou `Estilo.por_letra`; texto desenhado usa `Estilo.corpo(n)`. `Estilo.crescer(no)` refaz o que já está montado; meta `letra_teto` limita onde não há espaço (cartões das builds). `teste_opcoes.gd` percorre as telas em quatro tamanhos e acusa texto cortado.
- Raridade sem cor: pontos na cela e, no chão, uma pedra pequena por ponto em cima do losango (`Despojos._forma`), numa malha só.

- **Tamanho do que fica por cima do mundo:** `Hud.escala_da_tela()`. Até 720 pontos de altura, e em ecrã de toque até 1000, os botões são os do desenho; num monitor maior crescem muito menos do que a tela. As páginas cheias continuam a enchê-la: `Hud.jogando()` troca entre os dois. Ver em outras telas: `testar.py <jogo> --roteiros hordas,bolsa --telas monitor,largo,tablet,dobravel`.
- **Nitidez do cenário:** `get_viewport().scaling_3d_scale`; telas e letras não entram. Automática = primeiro degrau do `RitmoDaHorda` (`horda.json` → `ritmo_automatico.escalas`, 100, 85 e 70%): desce logo, a meio da luta; só no último degrau é que saem inimigos. A subir voltam primeiro os inimigos. Escolhida à mão, só os inimigos mudam.
- **Quadros por segundo:** um rótulo no canto de cima (`Hud.mostrar_quadros`).
- A tela deitada tem quatro filas de botões de 74: não cabe outra. Opção nova pede separadores.

### Quanto eles batem no Venâncio (`mundo.json` → `dificuldade`)
- `dano_deles`: vezes o dano, por força do lugar: 1,5, 1,75, 2,2, 2,4 e 3 (força 0 a 4 ou mais). `vida_deles` fica em 1. O dano nos lacaios não muda (`dano_em_lacaio_por_forca`).
- **Porquê:** com poção, mana e escudo, o piloto acabava o vale com 0,0 mortes. Mais tempo na poção (40 s), menos mana e mais vida deles, um de cada vez, não mudaram as mortes; só o dano mudou. O Casal leva menos porque é a primeira luta de quem começa. Medidas em `revisao/equilibrio-b1a.md`.
- **Quanto protege um golpe** (`classes/<classe>.json`, `corpo`): depois de apanhar fica `invulneravel_por_vida_s` (2,75) vezes a parte da vida que perdeu, entre 0,25 e 1 s. Golpe pequeno quase não protege; pancada de 45% dá 1 s. Com o limite de 45% por golpe, da vida cheia a zero são pelo menos 1,5 s, venham quantos vierem.
- **Limite** (`golpe`): um golpe sozinho não passa de 45% da vida de um Venâncio sem peças, do nível com que se chega àquela força (`nivel_previsto`; `Campones.vida_prevista`). O que passa de 25% ganha o aviso no chão. `teste_golpe_deles.gd` percorre todos os tipos, forças 0 a 9.

### Efeitos
`efeitos.json` tem a lista fechada de nomes; nome fora dela é erro. `Registro.ligar(id, efeito)`, `aconteceu(quando, dados)`, `durante(nome)`.
O que nasce de um efeito não dispara outro, salvo `limite.saltos`. Verbo novo: `Registro.ensinar(nome, chamada)`. O exemplo `ordem_que_rende` está provado em teste e fora do jogo.

### Modelos por id
`Dados.modelo("venancio-cardo/peito/3")`; `slug` = corpo, `slug/encaixe/qual` = peça, `slug/objeto` = solto. Ninguém monta caminho de arquivo.
`Dados.precisar(quem, ids)` lê o que falta e solta o que mais ninguém pede; `dispensar(quem)` ao sair. `"vale"` pede corpos e soltos (`Aquecimento.modelos`). Peça de kit não se pede: `Dados.peca(id)` lê-a ao vestir e nada a guarda.

### Nível
`rpg.json` → `nivel`: `maximo` (30) e `no_topo_exp_por_ouro` (10). No topo `Heroi.ganhar_xp` devolve 0 e o que chega vira ouro, com o resto guardado em `_troco`; o que sobra ao chegar lá também. Save de quem parou no 12 abre sem mudar nada.

### Save (`user://mundo.json`, versão 14)
**Da 12 para a 13 só entram campos:** `ondas` = `{degrau_aberto, partida, ultimo_chefe, apresentado}`, `recordes.ondas_degrau`, `recordes.ondas_almas` e `tormento_aberto`. `armas_vistas` passou a estar em `TIPOS_DO_HEROI`. `ondas.partida` = `{degrau, onda, almas}`, escrita no fim de cada onda; quando a partida acaba ganha `{baus, venceu, abertos, abriu, chefe_s}` e só se apaga com a conta fechada. Aberto o jogo com ela sem `baus`, paga como quem caiu, uma vez (`Ondas.retomar`).
**Da 9 para a 10 acaba a guerra** (`_de_9_para_10`): a cidade que já foi dele (`ja_tomou`), mesmo perdida ou em trégua, fica vencida para sempre e sem lenha a fechar rua. O tributo por recolher vai para o ouro e para o baú, os lacaios de guarda voltam ao exército até ao limite, e quem só devia escolher entre tributo e nomes acaba o prêmio. Os pontos e a vida de nomes já arrancados ficam. `teste_salvo.gd` abre dez saves de verdade, das versões 2 a 9, com cidade perdida (`salvo_v9_perdida`), trégua (`salvo_v9_tregua`) e vale todo com uma perdida (`salvo_v9_vale_perdido`), feitos pelo jogo de antes, e grava-os e abre-os outra vez.
Um save da 2a (`salvo_v9_2a.json`, jogado pelo piloto naquele jogo) abre com os mesmos números: `teste_salvo.gd`.
Da 8 para a 9 entram `livro`, `a_escolher` (as cidades já tomadas ganham a escolha), `recarga_da_ultimate` e o nível 12; as Lendárias de antes ficam como estavam, sem poder. Saves de verdade: `salvo_v8_casal.json`, `salvo_v8_vale_lendaria.json`; roteiro `salvo-da-b3`.
Da 7 para a 8 `tinta` vira `ouro` e entram `ferro`, baú, banca e as linhas à espera; as peças ganham `de`, `melhorias`, `ferro`, `trocas` e `trancada`.
Da 6 para a 7 as raridades e linhas mudam de nome com os mesmos números, e a cura por queda vira Roubo de vida (`Itens.de_linhas_velhas`; tabela em `pecas.json` → `guardada`).
Da 5 para a 6 o nível da peça vira Poder (×10), e nível, `linha` e `tipo` viram `familia` (`familias.json` → `de_nivel`, `Itens.de_nivel`). Os números são os mesmos: `teste_familias.gd` compara com `salvos_numeros_de_antes.json`, gravado pelo jogo de antes. Peça que não se entende fica em `guardadas`, como veio.
Da 4 para a 5 o calor vira vida e a brasa vira escudo, com os mesmos números; os extras das peças mudam de nome e a barra ganha o Estilhaço no primeiro espaço (`_de_4_para_5`). Save de verdade: `salvo_v4_nivel_8.json`.
Da 3 para a 4 os graus e treinos comprados voltam como pontos e a Árvore abre em branco (`Guardar._de_3_para_4`; a cópia do save antigo fica).
`{versao, heroi: "h1", herois: {h1: {...}}, mundos: {h1: {regiao, regioes: {vale_do_ermo: {mundo, ...}}}}, ...}`. O herói e o mundo dele são separados; as cidades vencidas estão em `mundo.forcas` (com a força que tinham), e `contas_ganhas` é do herói. `rpg.json`, `salvar.reservado`: o lugar do que ainda vem.
- Da 11 para a 12 a árvore é outra (`Guardar._de_11_para_12`): todos os pontos voltam (vale o maior entre os do nível e os que tinha), as habilidades que ele usava e a Suprema ficam aprendidas com um ponto, a Especialização volta de graça, e ao entrar aparece uma vez "A árvore mudou". Nenhuma peça se perde.
- Da 10 para a 11 o limite de lacaios passou das cidades para o nível (`rpg.json`, `exercito.conta_no_nivel`): `contas_ganhas` guarda os que o save já tinha a mais, e vale o maior dos dois (`Heroi.contas_a_mais`).
- v1 e v2 são migrados ao abrir, e o arquivo antigo fica em `mundo-v2.json`. Migração nova: uma função por salto (`_de_5_para_6`), na fila de `Guardar.migrar`.
- `mundo-anterior.json` é o de instantes antes: estragou o principal, abre esse. O ilegível vira cópia.
- Save de versão mais nova que o jogo: abre sem gravar por cima. Campo desconhecido volta para o arquivo como veio.
- Testes com saves de verdade: `salvo_v2_no_meio.json`, `salvo_v2_vale_zerado.json`, `progresso_v1_ponte_tomada.json`.

### Notas por arquivo

- `defesas.json`: um bloco por tipo de lugar; `ligada: false` tira a defesa inteira. Lista `..._por_n` = com 0, 1 e 2 ou mais conquistas.
- Save, campos novos: `emprestados`, `noticias` e, por cidade, `defesa`, `cartao`, `tempo`. Save antigo abre sem eles: `testes/salvo_v2_vale_zerado.json` é um de verdade.
- `habito`: cada fonte tem `ligada`. No save: `mundo.habito` e, por cidade, `golpes`.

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
- **Nenhum lugar pede ajudantes** (as seis classes; prova em `teste_sozinho.gd`, com a classe de prova):
  - Lenha e comporta: o golpe que não acha gente bate na pilha (`Jornada.golpe_no_vazio`, `Palco.lenha_em`), e o tiro para nela. Sem ninguém por perto ele vira-se para ela. `mundo.json`, `conquista.tranqueira`: `dano_do_heroi_vezes`, `dano_do_lacaio_vezes`, `heroi_a_m`, `heroi_vira_a_m`.
  - Anta: a laje pisada fica em baixo `pisada_s`; quando a pedra abre, o tempo recomeça. "Deixar" só aparece com um ajudante livre.
  - Dobre: `conquista.dobre.sozinho` é a parte do ritmo que ele faz só por estar no círculo. O "socorro" (a pessoa que vinha dar um corpo) saiu: já não há como ficar preso.
- **Prêmio da classe:** `reforco` e `fio` em `dados/classes/<id>.json`. `reforco.faz`: `lacaio_de_elite`, ou `fio` (`pct` a mais de dano por `dura_s`). `fio.em`: `lacaios` ou `heroi`. Os textos vêm da mesma ficha, por `TextosDosLugares.ganha(tipo)`. Classe nova: os dois blocos são obrigatórios.
- Atividade nova: uma classe em `jogo/lugares/`, uma linha em `Atividades._init`, textos em `TextosDosLugares`, pontos em `mundo/locais.gd`.

### A fortaleza vencida (`conquista.gd`, `mosteiro.gd`, `mundo/gente_do_mosteiro.gd`)
- Vence-se uma vez, para sempre: `EstadoDoMundo.forcas_tomadas` é a única lista de quem é dele, e nada a tira. `Jornada._tomar` numa já vencida não faz nada.
- O prêmio passa todo por `Despojos.ficar_com`: a peça, depois o cajado na primeira, e só então `Eventos.vale_tomado`, se era a última.
- `Mosteiro.casa(onde)` é o lugar seguro mais perto (pátio ou fortaleza); `onde(quem, casa)` acha chão livre à volta de onde a viagem o deixa (`ouro.json`, `mosteiro.na_fortaleza`). A mesma Aldara, o mesmo Rui e o mesmo baú mudam-se para lá quando ele chega: a banca e o baú são um só. Nenhum modelo novo.
- `Jornada._abrir_tudo` abre a lenha que ficou por derrubar.

### As Ondas (`ondas.json`, copiado do livro; `jogo/lugares/ondas.gd`; o desenho é `sem-fim.md`)
- **Fases:** `FORA` → `ONDA` (relógio) → `RESPIRO` → `ESCOLHA` → … → `CHEFE` (sem relógio) → `VITORIA` → `BAUS` → `FORA`. `RESPIRO` e `VITORIA` são o tempo de se ver o fim antes de a mesa cobrir tudo.
- **Quem entra** são bandos de `horda.json` com `Bando.de_cada_vez`, `entre_s`, `nao_vem` (o arco da capela), `xp_vezes` e `do_lugar`. O teto é o menor entre o da onda e o do aparelho (`Jornada.teto_de_vivos`). Adro vazio = o grupo seguinte entra já.
- **Dados:** `ondas[]` = receitas, `em_cena`, `elites`, `elite_forca` (2 = um poder, 3 = dois); `ofertas` = nome, textos, ícone e os campos que `Ondas.soma(campo)` junta (`onda_almas`, `elite_almas`, `chefe_almas`, `elites`, `corpos`, `a_mais`, `elite_ferro`, `elite_vida_pct`, `elite_pocoes`, `miram`) ou `_tem` procura (`lobo_um_em`, `chefe_elite`, `entre_s`, `rezadeira_um_em`, `pocao_volta_vezes`); `elite_tem` vale o de todas as ofertas. Oferta nova com estes campos não pede código.
- **O degrau** (`degraus` em `ondas.json`): `Ondas.do_degrau(d)` dá `{vida, dano, teto_pct}`, que o bando entrega a `Campones.ser_do_lugar`. Com isso a pessoa mede-se pelo Normal (ou pelo Fácil, até `facil_ate`) e não pela dificuldade do mundo; o dano conta depois do teto do golpe e tem o teto do degrau por cima. `pedir_degrau(n)` antes de `comecar()`; `degrau_a_seguir()` é o que "Outra vez" joga.
- **Saltar degraus** (`degraus.salto`: `[{ate_s, abre}]`): `chefe_s` conta só em `CHEFE`; ao vencer, `quantos_abre()` dá 0 se não era o mais alto aberto. `ondas.partida` ganha `abriu` e `chefe_s`, que a tela dos baús lê por `salto()`. `vencido(d)` = abaixo do aberto: é por aí que os Tormentos têm de perguntar. `Eventos.ondas_venceu(onde, degrau, abriu)`: `abriu` é quantos.
- **O chefe** é um membro com `vida_vezes`, um dos quatro de `chefe.quem`. A dupla (`junto`, em `rpg.json`) entra inteira e `_chefes` diz quem falta cair. Pede ajuda por `Jornada.chamar_reforco`, que pergunta primeiro às Ondas; `conquista.gd` não entra nisto.
- **Prêmio:** `Despojos.pagar_so_xp` na queda e `bau_das_ondas` no baú. O que pede escolha fica em `despojos.pendente` (`{"evento": "ondas"}` ou `{"ondas": true}`), e a tela dos baús volta depois dela.
- **Baú Lendário:** `Premios.do_bau` = `da_cidade` e, se nenhuma passa em `melhora_mesmo`, uma refeita. `por_melhorar` diz o lugar ("" = tudo no máximo) e decide também o texto da folha; no pior caso leva 56 ms. A conta é `Ficha.melhora`, a mesma da seta das telas; `Ficha.do_alto` faz só os quatro números do alto. Quem cai guarda `caiu_parte` (0,75).
- **Ver e medir:** `prova("vale_todo")`, `prova("no_adro")`, `prova("onda", n)`, `prova("onda_resta", s)`, `prova("com_ofertas", "a,b")`, `prova("dar_almas", n)`, `prova("quarenta")`, `prova("ondas_chefe_cai")`, `prova("chefe_das_ondas", "estevao")`, `prova("degraus", n)`, `prova("ondas_caem")`; `ondas_fase()`, `onda_agora()`, `degrau_agora()`, `degrau_aberto()`, `almas()`, `ofertas_em_vigor()`; roteiros `ondas`, `ondas-baus` e `ondas-peso`. Partidas do piloto: `testes/medir_ondas.tscn -- --sementes=0-2 --arvores=manda --teto=40 --ofertas=almas|ajuda|acaso --degrau=20 --chefe=caseira`; `--subir=5` joga cinco seguidas, sempre no mais alto aberto; `--so_chefe=1` salta as cinco ondas; `vida_do_chefe` é a vida dele de 10 em 10 s. Primeira vez de cada coisa: `medir_primeiro_uso.py --so ondas`.
- **As pinturas dos baús** são duas, fechados e abertos, da mesma câmera (`interface/nova/motor/baus.py`, `levar_baus.py`): a tela põe a primeira e recorta da segunda só o baú que ele abriu. Aqui só se usa a folha "luta": chamar a "telas" por um halo custava a folha inteira em vídeo.
- **Paliçadas:** `TerrenoMundo.rumo` contorna-as pela ponta mais perto. Antes, quem vinha de frente empurrava até elas caírem.

### As masmorras (`masmorras.json`, copiado do livro; o desenho é `masmorras.md`; as quatro abertas ao jogador: Galeria da Pedreira, Adegas de Vilar, Celeiro do Casal e Cisterna de Pedralva)
- **O terreno** é outro: `mundo/galeria.gd` (`Galeria extends Regiao`) cava-se ao entrar, a leste do vale, e larga-se ao sair. `Regiao.origem` diz onde começa; `TerrenoMundo.new(tamanho, origem)` faz toda a conta a partir dela. `Jornada.regiao` **continua a ser o vale**.
- **A troca de chão** é só em `Jornada._mudar_de_terreno(para)`, com a tela escura: herói, lacaios, Besta, cortejo, `Blocos.mudar_de_regiao`, `LuzDoLugar.mudar_de_regiao` e o sinal `terreno_mudou` (mapa pequeno). Os blocos de um saem antes de entrarem os do outro.
- **A regra** é `jogo/lugares/masmorra.gd` (fases `FORA, SALA, PASSAGEM, VITORIA`): portas, quedas, quem já pagou, prêmio. **Cada sala** é uma `SalaDaMasmorra` (limpar) ou uma que herda: `SalaDoPaiol`, `SalaDasVelas`, `SalaDoPoco`, `SalaDaForja`. Objetivo novo = uma classe e uma linha no `match` de `SalaDaMasmorra.de`.
- **Quem entra** vem sempre das bocas: `Bando.so_por` (lista de pontos) desliga a entrada à volta dele, o sumir por longe e o voltar a dormir.
- **Lá dentro** corre `Jornada._passo_na_masmorra`: sem mato, eventos, cidades nem viagem. Mudar a dificuldade fica pedido até sair.
- **Uma partida diferente da outra** (`jogo/lugares/sorte_da_masmorra.gd`): `nova` sorteia ordem (6), lado e listas (um bit por sala da tabela); `arrumar` devolve as cinco salas já no lugar. Os lugares são `planta.lugares` (avanço, portas `sul`/`norte` em x, `lado`); cada sala diz o `lado` para que foi desenhada e vira-se ao espelho se calhar num lugar ao contrário. `lista_b` traz só o que muda. Tudo sai da partida escrita, e por isso reabrir dá a mesma.
- **A regra da vez** (`regras` em `masmorras.json`): `Masmorra.soma(campo)` e `vezes(campo)` juntam as que valem. Campos que o código lê: `pedra`, `na_forja_a_cada_s`, `elites`, `andam_vezes`, `pocao_volta_vezes`. Regra nova com estes campos é só uma linha. Sabe-se antes de entrar (`regras_da_vez` é certa para o mundo e o número de vitórias). `Eventos.masmorra_oferece`: três quedas na mesma sala, uma vez por partida.
- **A pedra** é da sala de base (`SalaDaMasmorra._passo_da_pedra`): cada sala diz a sua regra em `da_pedra()`; a da Forja é a que abre o chefe.
- **Dados:** `salas[]` = `lado`, `bocas`, `grupos` [receita, quantos, x, avanço], `vagas` [receita, quantos] (entram pelas bocas quando sobram `vaga_com`), `pecas` [o quê, x, avanço, meia x, meia z, giro, alto, sólido?] e o campo do objetivo (`montes`, `velas`, `poco`, `chefe` + `pedra`). `elites_por_lugar` (como `em_cena`, `poderes_da_elite`, `regras_da_vez` e `atacam_a_mais`: um valor até ao Tormento 1, outro do 2 em diante, lido com `da_faixa`) = quantas elites traz cada lugar da fila. `regra` e `premio` são de todas.
- **O ar de debaixo de terra** não tem luz nenhuma do motor nem desenho a mais:
  - `LuzDaGaleria` pinta ao entrar uma imagem de 96 x 280 pontos (0,5 m cada, uns 0,1 MB): a penumbra de cada sala e as poças das tochas, e no quarto canal onde a água deixa musgo. `Blocos` entrega-a (`galeria`, `galeria_janela`) e `comum.gdshaderinc` lê-a em `luz_de_dentro`: uma leitura por ponto lá dentro, nenhuma no vale (janela a zero). Multiplica só o cenário; a gente, os avisos e os efeitos não a leem, e é por isso que se leem no escuro.
  - `TracoDaGaleria` veste as salas com peças sem corpo (`da_galeria`), desenhadas por `PecasDaGaleria` na malha do bloco. Parede de oeste e de norte: escoras e tochas. As baixas: candeias. Uma função por sala (`_boca` carris, `_paiol` armeiros, `_velas` nichos, `_poco` sarilho e água, `_forja` fornalha). Sala nova precisa da sua função, de uma linha em `FUNDO` e de uma paleta `galeria_<id>` em `locais.json`.
  - **O fogo** é de `ar.gdshader` (`FOGO` e `FAGULHA`), na malha de ar da sala: `ArDoLugar.labareda(pé, meia largura, altura, fagulhas)`. Serve também à fogueira do acampamento.
  - Peça com corpo só muda de desenho em `pecas` do livro, com a mesma medida (`zorra`, `bigorna`).
- **O que muda na sala** (montes, velas) vem de `coisas()` e desenha-o `arte/coisas_da_masmorra.gd`; o resto é dos blocos (`mundo/rocha_da_galeria.gd`).
- **Uma habilidade em área** que também deva partir os montes chama `Palco.abalar(onde, raio, dano_base, comando)`.
- **`Campones.expor(segundos, vezes)`**: leva mais de tudo por esse tempo. Não soma com a janela do golpe dele.
- **Firmar:** contas em `jogo/firmar.gd`, tela em `interface/tela_do_firmar.gd`. A Lendária do lado do chefe é `Premios.do_lado`.
- **Save** (campo da versão 14; `guardadas` da 15): herói `masmorras` = `{vitorias, firmeza, ultima_regra, ultima_ordem, partida}`; `partida` = `{qual, semente, ordem, espelho, listas, regras, sala, quedas, quedas_aqui, ofereceu, pagos, bau, pontos}`. Com partida aberta o jogo reabre à boca. `bau: true` = venceu e falta firmar; o resto do baú já foi pago.
- **Medir:** `testes/medir_masmorra.tscn -- --nivel=10 --dificuldade=normal --poder=30 [--arvores= --sementes=0-1 --teto=24 --so_golpe=2 --ordem=0-5 --espelho=1 --listas=0-31 --regras=sorteio]` (`--so_golpe=2` é a classe de prova: sem lacaios nem corpos, com habilidades). Roteiros `masmorra` e `masmorra-peso`. O robô pode chamar `na_masmorra()`, `masmorra_fase()`, `masmorra_sala()`, `masmorra_quedas()`, `masmorra_vitorias()`, `pedra_a_cair()`, `firmando()` e as provas `na_boca`, `na_galeria`, `sai_da_galeria`, `na_sala(n)`, `galeria_como(ordem, espelho, listas, "regra,regra")` (antes de `na_sala`), `tres_quedas`, `na_sala_em(x, avanço)`, `sala_cai`, `pedra_no_chefe`, `poderes_no_livro(n)`, `masmorra_vence`, `galeria_com_quarenta`.

- **Missões e Mapa:** `Metas._masmorra` entra no nível dela e nunca sai. Há uma folha só, a da Lendária mais perto (`Masmorra.a_melhor`), e a folha leva `"masmorra": id`; no Mapa cada lugar tem a sua (`TextosDaMasmorra.no_mapa` devolve um dicionário por id de lugar). O sinal que leva lá é `Masmorra.sinal_de(id)` (`"masmorra"` para a Galeria, `"masmorra:adegas"`), e `do_sinal` desfaz.

#### Mais de uma masmorra
- **Um objeto só** (`Atividades.masmorra`). `escolher(id)` troca `qual`, a regra, o prêmio, o lugar e a partida; só vale fora da partida. Fora dela escolhe-se a da boca mais perto. `regra` e `premio` = o de todas com o da masmorra por cima. `Jornada.jogar_masmorra(id)`.
- **Save 15:** `masmorras.guardadas = {id: partida}` guarda a partida a meio da que não está em uso. Um baú por firmar trava a entrada nas duas.
- **Masmorra nova:** uma entrada em `masmorras.json` com `nome, botao, artigo, de, em, venceu, vencida, resta, lugar, nivel, boca, chefe, da, promete, planta, salas`; uma função por sala em `TracoDaGaleria`, uma linha em `FUNDO` e uma paleta `galeria_<id da sala>`. Com `parede: {material, cor}` a rocha passa a parede direita dessa pedra e as escoras a arcos (`PecasDaAdega`).

#### As Adegas
- **A pipa** (`jogo/lugares/pipas_da_masmorra.gd`) é de todas as salas com `pipas` ou `solta`. Parada: tranqueira do terreno, que ele empurra a andar ou com um golpe (`tocar`). Solta: pela faixa do meio, com aviso. Não entra em `tranqueira()`, por isso os lacaios não lhe tocam. Quem a pipa apanha passa por `SalaDaMasmorra.apanha_com_a_pipa(c)`.
- **Salas:** `SalaDosToneis` (`esvaziar`), `SalaDasChaves` (`apanhar`), `SalaDaAdega` (`chefe_da_adega`, herda da Forja e põe o par de `rpg.json`). Campos só de uma sala: `acorda_a_m` e `montam_longe_m` (a Rampa não acorda da porta).
- **A Lendária e a Rara** saem do lado do chefe (`premio.lendaria.lado` e `vai_em` de `poderes.json`), nas duas.
- **Medir:** `medir_masmorra` leva também `--masmorra=adegas`, `--so_sala=5` e `--foge_da_pipa=1` (o piloto não usa as pipas contra o chefe). Roteiros `adegas` (do começo a vencer, o baú, três quedas e sair a meio), `adegas-missoes` e `adegas-peso` (40 de pé). O robô tem mais `pipa_avisa()`, `pipa_rola()` e as provas `na_boca(id)`, `na_galeria(id)`, `na_sala("id da sala")`, `empurra_pipa(i, x, avanço)`, `pipa_no_chefe`, `venceu_a(id, vezes)`.

#### O Celeiro
- **Os fardos** (`jogo/lugares/fardos_da_masmorra.gd`) são a regra inteira: `trocos` (um por tranqueira do terreno: `DE_PE, AVISA, ARDE, CINZA`), `filas` (troços, candeia, `atras`: os bandos que esperam) e `faixas` (chão inteiro que arde à ordem da sala). Um relógio por pessoa: círculos e faixa não somam. `perigo_em(onde)` diz de onde fugir (lacaios, por `Palco.onde_doi`, e piloto). Guarda a sala por referência fraca.
- **O que é igual à água da Cisterna** está em `TapaChao` (`jogo/lugares/tapa_chao.gd`): `filas`, `atras`, `prende`, `presos`, `por_abrir`, `convida`, `lembra`. A sala chama-lhe `tapa`; `fardos` e `agua` são para o que é só de cada um. O desenho dos dois herda de `EfeitoDeSala`.
- **Acende-se** a andar contra a candeia, ou por `Masmorra.tocar_sinal` (golpe ou tiro no vazio). `abalar` não chega lá. Os tiros passam por cima (`Terreno.onde_para_o_tiro`).
- **Quem está atrás** é `Campones.guardado`: nem susto nem tropeço o acordam. `SalaDaMasmorra.a_que_chama` escolhe a fila que a seta mostra; `_contam` diz que grupos é preciso vencer; `_mais_grupos` é onde a sala junta os seus.
- **O desenho** (`arte/fardos_a_vista.gd`): quatro `MultiMesh` (palha, candeias, chão, chamas) e uma malha para a faixa, para toda a sala. Entra em `Efeitos.ensaiar()`.
- **Salas:** `SalaDosCurrais` (`escolher`; campo `currais`: `abrir`, `sao`, `com` = entram ao abrir, `seguem`, `foge_s`) e `SalaDoFogoAtras` (`avancar`; campo `fogo_atras`: `faixas` com `aos_s`, `aviso_s`, `dura_s`, `abre_antes_s`; a faixa n é a da fila n). O sinal e o nome por cima de cada curral são `SalaDaMasmorra.rotulos()`, desenhados por `interface/rotulos_da_sala.gd`. `boca.de_tabua` troca a boca.
- **`SalaDoCarro`** (`acompanhar`; campo `carro`: `caminho`, `junto_m`, `velocidade`, `acende_a_m`, `chegam` = `fila_n`, `ponto_n` ou `fim`). Uma fila com `ponta` e sem `candeia` só ela a acende. O carro desenha-se por `coisas()`; a chama do braseiro é de `FardosAVista` (`FardosDaMasmorra.lumes`), que a vira para a câmera.
- **`SalaDaCaseira`** (`chefe_do_celeiro`, herda da Forja; campo `chamado`). Estados `LUTA, VAI, CHAMA, FOGE_DO_FOGO`. `Campones.chamar_em(ponto, passo, com_gesto)` leva alguém a um sítio sem lhe tocar na vida; `voltar_a_luta()` solta-o. O fogo que a apanha entra por `apanha_com_o_fogo`.
- **O baú:** `premio.lendaria.encaixe: "escolhe"` deixa `despojos.pendente = {encaixe: true, poder, quantas}`; a tela `Escolha.abrir_para_onde` chama `Despojos.lendaria_para(encaixe)`, que sorteia e deixa `{do_encaixe, itens}`; `ficar_com` fecha. `Principal` guarda entre uma e outra, e com `encaixe` à espera abre Firmar primeiro. `premio.peca_em: "mais_fraco"` = a Rara vai para `Premios.mais_fraco`.
- **Medir:** `--masmorra=celeiro --ordem=0 --so_sala=1..5`; `--currais=0,2` escolhe os dois; `--cedo=4` acende as filas das Costas com tantos ainda de pé (-1 = só com a sala vazia); `--foge_do_fogo=1` não pega fogo ao monte da Caseira. `chamados` = [quantas vezes chamou, quantas o fogo calou]. `fogo` = filas que ele acendeu, as que se acenderam sozinhas, toques nele, nos lacaios, nos outros, e quantos caíram ali. Roteiros `celeiro` (boca, Eira até vencer, queda, sair), `celeiro-peso` (24 e 40 de pé), `celeiro-currais`, `celeiro-carro`, `celeiro-costas`, `celeiro-caseira`, `celeiro-bau` (Mapa, Missões, e o baú com o jogo fechado em cada tela). O robô tem mais `fardo_avisa()`, `fardo_arde()`, `filas_abertas()`, `faixa_avisa()`, `faixa_arde()`, `carro_chegou()`, `caseira_chama()`, `caseira_aberta()`, `mesmas_pecas()` e as provas `com_o_carro`, `caseira_vai`, `fogo_no_monte`, `lembra_as_pecas`, `acende_fila(n)`, `gente_aqui(quantos, x, avanço)`, `ele_cai`.

#### A Cisterna (`masmorras.md` 9.12)
- **Aberta.** O campo `"escondida": true` continua a existir para uma masmorra por acabar: tira-a de `Masmorra.todas()`, e com isso do Mapa, de Missões, da boca e dos sinais. Ao ligar, apaga-se. A nova entra sempre no fim da tabela: a primeira tem o sinal sem nome. Save: a mesma versão; quem já jogava fica com as vitórias, as partidas a meio e o vale iguais (`teste_jogo_salvo_antes_dela_abre_e_fica_igual`).
- **Sem verde:** nas salas dela `FUNDO[...].musgo` é 0 e o lodo das beiras é ardósia; a humidade vem de `molhados` ao pé das paredes. A sombra da pedra da regra da vez assenta à altura da água (`Masmorra.agua_em`).
- **Dados:** campo `agua` da masmorra (tempos, alturas, lentidões, `atola`) e, em cada sala, `aguas`: `tanques` (`caixa` [x, avanço, x, avanço], `fundo`, `cheio`, `atras`), `comportas` (`em`, `leva` [de, para], `uma_vez`, ou `a_cada_s` + `aviso_s` + `so_ela`), `vagas_esperam`; nas Três Comportas também `com` e `seguem`. Duas comportas com o mesmo `leva` são duas rodas da mesma água.
- **A regra** (`jogo/lugares/agua_da_masmorra.gd`): `tanques` (com `nivel` de 0 a 1), `pares` (`PARADA, AVISA, MUDA, DESCANSA, GIRADA`; `foi` = onde está a água) e `rodas`. `girar(par)`, `pode(par)`, `molha(onde)`. Um fundo perde uma parte por cada comporta que o vaza; vazio, abre a tranqueira e não volta a fechar.
- **Quem está dentro:** ele e lacaio por `Palco.passo_do_chao` (1 fora daqui); os outros por `Campones.molhar_os_pes`, que dá Lentidão à gente comum e, em elite e chefe, mexe só no passo, para não lhes encher a barra. `Palco.agua_aos_pes` levanta o aro.
- **O desenho** (`arte/agua_a_vista.gd`): quatro `MultiMesh` (água, tábuas, rodas, lumes). A lâmina, os regos, a beira que pisca e a espuma são o mesmo sombreador (`mundo/sombreadores/agua_parada.gdshader`, opaco, material de `Blocos`, para receber a luz pintada e os lumes); `INSTANCE_CUSTOM.w` diz qual. Beiras, obra da comporta e braseiros: `mundo/pecas_da_cisterna.gd`, assentes nos blocos.
- **Salas:** `SalaDasComportas` (`abrir`) e `SalaDosBraseiros` (`apagar`; campo `braseiros`: `onde`, `apaga_s`, `com`, `seguem`). O Tanque e a Maré são a sala de base. `SalaDaCisterna` (`chefe_da_cisterna`, herda de `SalaDaAdega`).
- **Atolar** é da água (`_passo_de_atolar`, `pode_atolar(c)`, `atolados`): um relógio por pessoa de `atola.quem`, e `Campones.expor`. **A ordem** é da sala (`ordem_de_agua`; `_para_onde()`): põe `ficha.ordem_da_sala` no chefe, e o jeito `capataz` deixa de ordenar por si. `agua.sozinha_vem()` = vem aí por mão de outro. `JeitoInvestida` não começa nem continua com os pés na água.
- **Molhado e Descarga:** `Campones.molhar()` e `Palco.descarregar(de, golpe, autor)` (`descarga` em `elementos.json`). **Chão das elites:** `Elites.apagar_em(molha)` devolve onde apagou e emite `area_apagou(n)`.
- **O prêmio** (`lendaria.poder: "falta"`): `Premios.do_que_falta`, `que_faltam`, `melhor_sorte`, `sem_poder`; `Despojos.pendente = {do_que_falta, mais, itens}` (vai inteiro no save, versão igual) e `acertar_os_repetidos` ao firmar; tela `Escolha.abrir_do_que_falta`. `Masmorra.que_da()` e `que_promete()` trocam o texto quando já não falta nenhum.
- **Medir:** `--masmorra=cisterna --ordem=0 --so_sala=1..4`; `--comportas=0,2,1` diz a ordem; `--foge_da_roda=1` tira ao piloto o cuidado de sair da água e de a usar contra o chefe; `=2` faz também com que atolar não descubra. `atolar` = [dano à dupla, parte a mais por atolarem, vezes que atolaram, vezes que ele mandou, vida dele]. `agua` = por sala, rodas que ele girou, vezes que mudou sozinha, e segundos de gente dentro. Roteiros `cisterna` (boca, Tanque até vencer, queda, sair), `cisterna-peso` (24 e 40), `cisterna-agua` (só fotos), `cisterna-braseiros`, `cisterna-mare`, `cisterna-comportas` `cisterna-comportas-meio` (duas ordens), `cisterna-chefe`, `cisterna-missoes` (as quatro no Mapa, a folha, a entrada, a regra da vez), `cisterna-pedra` (a regra da pedra por cima da água), `cisterna-bau` (mapa, missões, escolha, fechar e abrir, nenhum a faltar) e `cisterna-inteira` (da boca ao prêmio, pelo piloto). O robô tem mais `agua_avisa()`, `agua_muda()`, `agua_no_tanque()`, `rodas_giradas()`, `mares()`, `braseiros_apagados()`, `na_agua()`, `almotace_atolou()`, `almotace_ergue_o_braco()`, `almotace_mandou()` e as provas `no_nivel_da(id)`, `gira_a_roda(n)`, `agua_em(0 ou 1)`, `almotace_em(cheio?)`, `almotace_manda(vida)`. Num passo de piloto, `"escolhas": {"comportas": [0, 2, 1]}` muda as variáveis dele.

### Eventos do mundo (`eventos.json`, `jogo/regente.gd`; o desenho está em `eventos.md`)
- Evento novo: uma linha em `eventos`, uma em `paletas`, uma classe em `jogo/eventos` e o caso dela em `Regente._novo`. `ligado: false` tira só aquele; `ligados: false` tira todos.
- **Mancha com quatro canais** (`mundo/corrupcao.gd`): r = tomado, g = janelas mortas, b = evento, a = rasto. O canal guarda a distância até à borda, e a paleta diz até onde vai (`ev_cresce`):
  crescer e encolher é mudar um número, não repintar. r e g ninguém toca, por isso tudo volta como era. Com a paleta a zero, 15 vistas saíram iguais ponto a ponto às de antes.
- `CoresDoEvento` traduz a paleta em quatro números de sombreador (`ev_chao`, `ev_brilho`, `ev_mais`, `ev_cresce`), por `Blocos.tingir`. O céu é uma camada: `Ceu.cobrir(paleta, quanto)`, com `luz_minima`.
- Um aviso de evento a cada 90 s no mínimo (`Regente`). O que acontece a meio sai numa linha (`Conselhos._linha_do_evento`).
- Na beira da tela, no máximo `marcas_na_beira` (2), por urgência: `Hud._so_as_urgentes`.
- Transbordo: com nomes que já pagam uma cova, a gente demora `respiro_com_nomes_s` a vir, e à beira dela (8 m) não vem. Sem isso ninguém chegava lá: o piloto juntou 300 nomes e não gastou nenhum.
- Save: `evento`, `rasto` e `saco` no mundo; `fome` e `recordes` no herói. Sem subir a versão: save antigo abre sem eles.

## O que mudou em `nucleo/`
- `ator.gd`: `posturas.json`, gesto só do tronco por cima do andar, pés para um lado e tronco para outro, peça pendurada, `saltar_para`. `lutador.gd`: anda a meio de um gesto com os pés no rumo certo.
- `lutador.gd`: `anda_preso()`, a parte da velocidade que resta a meio de um gesto (0 = plantado, como sempre).
- `ator.gd`: `segurar(pose, segundos)`, a pausa na antecipação. Tempo da ação na física; `marco`, `soltar()`, `congelar()`, `levantar()` (sair da morte).
- `ator.gd`: `por_cima(anim, raizes, soltos, entra, sai)` toca um gesto só em alguns ossos, por cima do ciclo; `por_cima_em()` diz o segundo (-1 = nenhum). Não é ação: golpe e esquiva cortam-no. Só imagem.
- `ator.gd`: `encaixe_em(onde)` dá lugar e giro de uma coisa num osso; `pendurar(id, onde)` deixa-a lá. Serve para todo jogo.
- `ator.gd`: `osso_em(nome)` e `tem_osso(nome)`, iguais no corpo inteiro e no de lote; `_tocar` é o único que mexe no `AnimationPlayer`. `dados.gd`: `uma_vez(nome, montar)` guarda o que se monta uma vez por partida (uma variável estática num script vazava ao sair). Servem para todo jogo.
- `lutador.gd`: sem corpo de física; equipe e `livre_em`. `camera_jogo.gd`: `desvio` e `enquadrar_pelas_regras()`.
- `robo.gd`: dedo por `Input`; passos `espera`, `quando`, `piloto`, `cena`. `dados.gd` guarda os modelos lidos.

- `eventos.gd`: sinais das defesas (`mensageira_correu`, `faixa_acesa`, `linha_abriu`, `trincos_bateram`, `emboscada_saiu`, `carro_caiu`, `noticia`...). Só deste jogo.
- `eventos.gd`, lugares: `atividade_comecou`, `atividade_parou`, `no_lugar(que, onde)` (som e nuvem), `andamento(onde, parte, cor)` (barra). Só deste jogo.
- `camera_jogo.gd`: `olhar_tambem(ponto, segundos, parte, recua)` divide o quadro com outro ponto.
- `robo.gd`: `por_foto` no `robo.json` (desenhos em cada foto); na saída o jogo para antes de calar os sons. Sem isso, um golpe no último quadro dava "resources still in use".

- `ator.gd`: `agir(..., como)`, `ponto(osso)`, `so_malha(nome)`, `falta_para_o_impacto()`. `dados.gd`: `modelo`, `precisar`, `dispensar`.
- `som.gd`, `AVISOS`: os sons de perigo. Um deles a tocar nunca perde a voz para outro som; com as 12 cheias de avisos, o som comum cala-se. Aviso novo entra nessa lista.
- `som.gd`: com a sala cheia os sons comuns entram mais baixo (`MENOS_DB_POR_VOZ`); `nao_cortar(nome)`; sinal `tocou(nome, db)` para contar; laços `ambiente_*` no barramento dos efeitos. Servem para todo jogo.
- **Medir a mistura:** `testes/medir_som.tscn` (SEM `--fixed-fps`) grava a sala do Almotacé com 40 de pé, e `medir_som.py <pasta>` dá picos, distorção e quem soava.
- `som.gd`, várias gravações: `nome_1`, `nome_2`... na pasta e `Som.tocar("nome")` escolhe, sem repetir a última. `IGUAIS`: cópias do mesmo som ao mesmo tempo.
- **Sons de uma classe:** pasta `sons/<classe>/` e bloco `sons` da ficha; o aquecimento lê os da classe em jogo. Ver `som.md`.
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
- **Sinal de luz no mundo:** uma forma de `Claridade` (`arte/claridade.gd`), nunca `Pedreiro` com o material "luz". As formas dividem um sombreador, já no ensaio: forma nova não custa programa. `Claridade.tinta()` é de todos; quem muda `abre`, `tinta` ou `corpo` pede `tinta_nova()`.
- **Luz colada a uma casa** leva o número dela em UV2.y (`porta["quem"]`): encolhe e apaga-se quando a câmera corta a casa. Porta de costas para a câmera só dá o clarão do chão.
- **Avisos de golpe:** a malha diz em UV2 quantos metros mede (`aviso_no_chao.gd`); sem isso a borda estica com o alcance.
- `Shader.new()` por objeto monta um programa por objeto. Divida um só, como `aviso_no_chao.gd`.
- O robô pula a espera (`Aquecimento.depressa`); o passo `{"carregando": true}` no roteiro a mostra no ritmo de verdade.

Medir na página exportada, no Chromium: `python3 jogos/vilar-do-ermo/medir_primeiro_uso.py [--nome depois] [--so jogando]`; `--comparar antes,depois`. Só os eventos: `--so eventos --uma-vez`.
O que vale em qualquer aparelho é a conta de programas montados durante o jogo, que tem de ser 0. Os milissegundos são do desenho por processador.

| Chromium daqui, desenho por processador | Antes | Depois |
|---|---|---|
| 200 s de partida de verdade, com o piloto: programas montados | 46 | 0 |
| A mesma partida: quadros acima de 200 ms, e o pior | 5, 661 ms | 0, 175 ms |
| Cada defesa pela primeira vez: programas montados | | 0 |
| Os sete lugares do campo (chegar, começar, cada acontecimento, prêmio): programas montados; pior quadro | | 0; 173 ms |
| 180 s de partida com o piloto nas covas e na carvoaria (`--so nos_lugares`): programas montados; pior quadro | | 0; 206 ms |
| 128 primeiras vezes: programas montados | 111 | 0 |
| Pior quadro: erguer; quarteirão cai; golpe pesado do Cepo | 2150; 2450; 752 ms | 110; 83; 128 ms |
| Página aberta até poder tocar em Começar | 9,3 s | 15,5 s |

Quadro comum nessas rodadas: 90 a 210 ms, porque quem desenha é o processador.

Medido e não feito: reserva de figuras prontas. Um grupo de 6 entra em cena em 4 a 17 ms; o sombreador custava de 250 a 2.000.

## Armadilhas
- **Cópia de material que só um nó usa:** quando o nó sai, a Godot deita fora o sombreador, e o seguinte monta-o outra vez a meio da luta (na Besta, 5 programas). Guarde uma cópia viva **e chame `get_rid()` nela**: antes disso ela não segura nada. `medir_primeiro_uso.js` escreve "PROGRAMA gémeo" quando o texto do sombreador refeito é igual ao da abertura.
- **Peso das animações:** `addons/pagina_leve/poses.gd` tira, ao exportar, as chaves que a interpolação já dá. Quem corre é `encolher.gd`; mexer em `plugin.gd` não muda a página. `Animation.compress()` rebenta a Godot 4.7.2.
- **Quem já está parado não se para outra vez** (`Estados._parar`): duas travas no mesmo golpe, a mais longa primeiro.
- `PREMUL_ALPHA_FACTOR` não compila no Compatibility da 4.7.2. Com `blend_premul_alpha` escreva `ALBEDO = cor * pow(soma, 2.3)` e `ALPHA = tapa`.
- Quadro transparente que passa abaixo do chão sai cortado a direito: `elementos.gdshader` aproxima a metade de baixo na profundidade.
- `medir_primeiro_uso.py`: os desenhos medidos depois de "Prêmio: três Lendárias" vêm com uns 75 a mais, porque o guião escolhe a peça sem o botão Ficar. No jogo não acontece. Meça os lugares sozinhos (`--so covas` ou `--so vale`).
- `--import` reescreve o `project.godot` e apaga os comentários: reponha-o com o `git` antes de gravar.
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
- A abertura apaga o mundo da janela (`disable_3d`). Cena que entrava depois dela saía cinzenta, e o robô dava-a por boa: `principal.gd` acende-o ao sair, e `testar.py` recusa foto vazia.
- "Jogo novo" troca a `Jornada`: quem guarda referência a ela (aquecimento) tem de receber a nova.
- Porta que fecha sozinha: tire antes quem está no vão. A pedra da anta assentou com o lacaio da laje no corredor e nunca mais abria (1 em 12 jornadas do iniciante).
- Peça guardada abaixo do chão (`y = -50`): para saber se está perto, meça sem a altura.

## Robô: o que ele pode chamar na cena principal
- **Conferir:** `estado` (aquecendo, abertura, jogando, pausa, mapa, ficha, escolha, vitoria, opcoes, derrota), `vida`, `mana`, `pocoes`, `escudo`, `esquivando`, `estilhaco_no_ar`, `estilhaco_pegou`, `lacaios`, `contas`, `inimigos`, `corpos`,
  `nivel`, `pontos`, `pecas_no_corpo`, `pecas_na_bolsa`, `conquistas`, `etapa_do_casal`, `faltam(lugar)`, `onde_estou`, `marco`, `mortes`, `uso`,
  `destino_marcado`, `comecou`, `andou`, `pode_andar`, `golpeando`, `chamando`, `gesto_do_novo`, `desenhos_dele` (malhas do Venâncio), `gesto_valendo` (o gesto no instante do efeito), `lacaio_golpeia`, `ela_corre`, `ela_bate`, `ferro_tocou`, `linha_de_pe`, `linha_por`, `linha_recuou`, `chao_aceso`, `laminas_presas`, `portas_batendo`,
  `carros_caidos`, `de_costas`, `noticia_na_tela`,
  `habito`, `chefe_golpeia`, `ponto_do_golpe` (comeca, aviso, golpe, queda), `de_costas_na_tela`, `lugar_aqui` (livre, andando, fechada, feita), `lugares_feitos`, `covas_esperam`, `cova_brilha`, `anta_aberta`, `pedra_vem`, `mo_gira`, `mo_na_marca`, `escudo_alto`, `corpo_ao_alcance`, `inimigo_perto`, `luta_cheia`, `avancando`, `estourou`.
- **Dificuldade e opções:** conferir `dificuldade`, `dificuldade_pedida`, `opcao` com `"com": ["musica"]` (`conferir` aceita `com`). Chamar `ja_caiu_aqui(n)`, `chamar_chefe(cidade)`, `largar_raridades`. Botões: `Opções`, `Dificuldade Fácil`, `Música menos`, `Letra Maior`, `Mudar para Normal`.
- **Pátio:** chamar `ir_ao_patio(quem)`, `abrir_patio(quem)` (aldara, rui, bau), `dar_ouro(ouro, ferro)`, `vestir_armadura(familia)`, `sem_escurecer`. Ler `ouro`, `ferro`, `pecas_no_bau`, `a_escolher`, `primeira_linha`. Roteiros `patio`, `armadura-cova`, `armadura-manto`, `conjuntos`.
- **Lendárias e Ultimate:** chamar `dar_poder(id, encaixe, sorte)`, `por_no_livro([ids])`, `dever_lendaria(cidade)`, `por_a_recarga(s)`. Ler `poderes_na_bolsa`, `poderes_vestidos`, `poderes_no_livro`, `velas`, `ultimate_falta`, `trevas_a_vista`. Botões `Trevas`, `Ficar`, `Prêmio`, `Aba Gravar`, `Aba Brasa`, `Poder <nome>`.
  Roteiros `lendarias`, `gravar-no-vale` (o prêmio ensina, e o Rui abre em Gravar), `oficio-de-trevas`, `salvo-da-b3`, `peso-trevas` (pior quadro) e `peso-trevas-moinho`. Numa escolha de peças, tocar só marca; quem leva é `Ficar`.
- **Etapa 2b:** chamar `levar([habilidades], [nós])` (escreve e põe na barra), `montar_leque(n, metros, graus)` (gente parada com 900 de vida), `repor_tudo`, `acender_na_arma(n)`, `partir_o_gelo`, `vestir_a_ultima`. Ler `velas_na_arma`, `velas_cravadas`, `apagou`, `alguem_lento`, `alguem_arde`, `alguem_gelado`, `alguem_sangra`. Botões `Sopro`, `Vela`, `Apagar`, `Aba Frio`. Roteiros `corrente`, `frio`, `brasa`, `tenebrario`, `variacoes`, `estados`.
- **Chamar (builds):** `dar_arma(tipo, elemento, poder)`, `dar_familia(encaixe, familia, poder)`, `escrever_nos([ids])`, `escrever_arvore([ordem], [barra])` (apaga e escreve de novo), `por_estados(um, outro)`, `abrir_cova_a_frente`, `estalar_ja`, `ir_ao_marco`, `por_salvo_antigo(nome)`. **Ler:** `caminhos`, `corrente_no_ar`, `grau_de(id)`, `pontos`, `arma_na_mao`, `alguem_com(estado)`, `alguem_com_estado`, `lamina_no_ar`, `bola_no_ar`.
- **Chamar:** `dar_exercito(n)`, `dar_niveis(n)`, `dar_peca(encaixe, poder, raridade)`, `vestir_o_mais_cheio()`, `montar_investida(metros)`, `chefe_investe()`, `em_guarda()`, `mostrar_familias(armadura, arma)` e `mostrar_mistura(cabeca, peito, bracos, pernas, pes)` (só o desenho), `ver_de_perto(metros, inclina, volta)`, `por_corpo_a_frente`, `por_em(x, avanco)`, `ir_para_lugar(id)`,
  `ir_para_quarteirao(id, i)`, `vencer_quarteiroes(id)`, `vencer_chefe(id)`, `encher_dobre`, `tomar(id)`, `matar`, `perder_vida(n)`, `por_mana(n)`, `gastar_pocoes`, `dar_escudo(n)`, `montar_alvos(n, m)`, `a_volta_do_corpo`,
  `prova(qual, a, b, c)` (métodos de `Provas`: corrida, alcancar, ponte, na_faixa, sobram_dois, pelas_costas, trecho, rearmar, estouro_na_linha, pegadas,
  trecho_falso, na_estrada_de, duas_tomadas,
  tomada(id), ao_marco(id), no_lugar_de("aldara", id) (também rui e bau, na fortaleza vencida), inimigo_novo(tipo, m), derrubar_o_novo, garca_recua(m)),
  lugares do campo: lugar_de_fora(id, m), no_ponto(id, "laje/1"), proxima_cova, cova_errada, ao_pe_do_veio, no_meio, quase_tudo_quebrado, comporta_quase, forno_quase, sem_guarda, na_vista_da_ronda, mapa_andado, no_mapa(id);
  eventos: `comecar_evento(id)`, `faltam_ao_evento(s)`, `falta_ao_rasto(s)`, `dar_nomes(n)`, `encher_o_espanto`, `dar_fome(n)`, `ir_ao_alvo_do_evento`, `limpar_a_luta`, `sem_encontros`
  (e para conferir: `evento` ("transbordo corre"), `rasto`, `nomes`, `nomes_abaixo_de_60`, `cacada`, `aviso_no_chao`, `elites`);
  `montar_roda(n, lacaios)`, `montar_pior_quadro`, `fechar_e_abrir`, `zerar_progresso`.
- Botões por nome: `Atacar Esquiva Poção Estilhaço Avançar Estalar Cortejo Uso Pausa Mapa Bolsa`, `Peça N`, `Vestir`, `Trancar`, `Aba Árvore`; na Árvore, `Aba Básica|Principal|Exército|Corpos|Frio|Suprema|Especial`, `Nó <nome>`, `Escrever`, `Provar`, `Apagar`, `Espaço N`, `Fechar`, `Opção N`.

## Piloto (`testes/piloto_mundo.gd`) e medida
`medir_jornada.py --build manda|estoura|queima|aguenta` segue uma das árvores de piloto e veste a arma dela; `--build s7` sorteia uma árvore com a semente 7; sem `--build`, o básico, sem Especialização e só de osso. `--processos 2` diz quantos jogos correm ao mesmo tempo. A última linha diz quantas vezes cada nó fez efeito.
**Árvore livre (30/12, Normal, ordens CVP, CPV e VCP).** Minutos e mortes por jornada; o jogo de antes, com o mesmo piloto e as mesmas ordens: Coveiro 21,1 e 0,5, Fogueira 17,9 e 0,3.
| Árvore | min | mortes | com `elites:chefia/vida_vezes` [10,10,10,12,14] |
|---|---|---|---|
| manda (6 jornadas) | 17,5 | 0,5 | CVP e VCP: 18,6 → 16,1 |
| estoura (6) | 23,2 | 0,5 | 19,6 e 0,3 |
| queima (6) | 24,4 | 0,8 | 22,1 e 0,5 |
| aguenta (6) | 20,6 | 0,7 | CVP e VCP: 22,2 → 25,1 |
| 12 sorteadas (1 cada) | 25,2 | 1,6 | as cinco piores: 33,1 e 2,8 → 25,6 e 1,6 |

O tempo a mais está todo em Pedralva quando ela é a última: as elites de lá têm 19 vezes a vida comum. Baixar `mundo.json` → `vida_por_forca` de 0,17 para 0,13 quase não mexe.
A jornada acaba no nível 8 ou 9, com 8 a 11 pontos: 46 das 91 escolhas nunca chegam a ser escritas nela. Essas só `teste_escolhas.gd` as prova.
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
Bebe com a vida em 45% (60% no sossego), esquiva com o botão em parte dos golpes que vê, e gasta a mana no Estilhaço guardando a das outras.
Depois de cada cidade, e com a bolsa cheia fora de um cerco, vai ao pátio: desmancha, vende, compra o que melhora mais de 6% e melhora o que veste (`--gasta 0` desliga). A meio de um cerco nunca sai: antes disso, 4 de 16 jornadas no Difícil perdiam a cidade e não acabavam. O registro de cada lote tem uma linha `RASTO` a cada 30 s, com onde está e o que quer.
Larga um evento em que ninguém cai há 45 s. Uma jornada que não acaba sai como "PAROU", com o lugar e quem estava perto.
Sai do chão marcado por uma elite: quem viu o aviso (`esquiva`), a tempo; quem não viu, meio segundo depois de arder. Antes ficava lá dentro, e metade das mortes no campo era isso.
A saída diz com quem morreu, quem lhe tirou a vida nos últimos 5 s, quanto levou da vida cheia a zero e quanto tempo passou em cada sítio (`como_morreu` no JSON).
`medir_armas.tscn` põe as armas lado a lado: dano por segundo em um, numa fila e numa roda, e a vida que ele perde a lutar parado ou a recuar (`--bando=almotace` ou `miliciano:brasa,vizinha`).
`medir_supremas.tscn` joga a mesma luta com o Ofício, com a Besta, com ela sem ocupar lacaios e sem Suprema; compare aos pares, pelas sementes (`tempos`).
`medir_ondas.tscn` aceita `--arma=varinha_de_osso` e `--suprema=ossario_aberto`.
`medir_jornada.py --arma varinha_de_osso`: o vale inteiro com essa arma. Com ela o piloto recua enquanto atira.
`medir_horda.tscn -- --alvos '--golpe=pa:{"alcance":2.4}'` mede uma arma com campos trocados.
Joga melhor que gente: sabe a distância exata e nunca se perde.

`--guarda arquivo.json` grava cada jornada; a saída traz poções por cidade, poções ao chegar ao chefe, parte da luta sem mana, e vida perdida por luta e por lugar. Hábil: `--esquiva 0.9 --vagar 0.5`.
**Sem a guerra (2026-12-27, 32 CVP, nenhuma travada).** "Gravou" = já gravou de volta de Vilar, e no vale.
| Dificuldade, build | Mortes | Minutos | Ouro ganho | Gravou | Gravações | Poderes ao tomar a última |
|---|---|---|---|---|---|---|
| Normal, nenhuma | 0,0 | 11,7 | 2 322 | 62%, 81% | 1,28 | 3,3 |
| Difícil, nenhuma | 0,3 | 12,8 | 2 902 | 62%, 75% | 1,41 | 3,5 |
| Difícil, Coveiro | 0,9 | 17,4 | 2 958 | 62%, 84% | 1,62 | 3,4 |

A jornada do Coveiro que não acabava (1 em 16) era a guerra: uma coluna tomou Vilar aos 943 s, com ele em Pedralva, e o tempo esgotou-se a retomá-la.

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

Ainda com a coluna da guerra, que saiu em 27/12, e o hábito, 16 jornadas por linha, nenhuma travada. Pior etapa de cada cidade, por tentativa; "sem" = os dois desligados, medido no mesmo dia:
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

### Com e sem as atividades do campo (`--lugares 1`, `testes/piloto_lugares.gd`)
O piloto faz os sete lugares no caminho de cada cidade, com enganos de gente (esquece uma cova em 6%, erra o compasso em 0,1 s). Mediano: 16 jornadas por linha; iniciante: 12 sem, 20 com.
| Quem | Mortes, sem → com | Minutos, sem → com | Nível ao fim | O que mudou |
|---|---|---|---|---|
| Mediano, C V P | 0,3 → 0,2 | 16,0 → 23,2 | 8,2 → 8,9 | Vence o chefe do Casal na primeira: 89% → 100% |
| Mediano, C P V | 0,5 → 0,4 | 14,5 → 23,3 | 8,2 → 8,9 | Chefe de Vilar 94% → 84% |
| Iniciante, C V P | 2,5 → 1,4 | 20,1 → 27,1 | 8,8 → 9,0 | Chefe do Casal 63% → 95%; de Vilar 75% → 91% |

Diferenças de uma ou duas mortes em 16 jornadas são acaso; só a do iniciante é grande. Nenhum prêmio foi mexido. Ermida: o iniciante morre 9 vezes em 20 (o Cepo da porta, sozinho); o mediano, 1 em 32.
Covas: o iniciante acerta em 8 de 20.

## Cenário
- **`mundo/relevo.gd`:** 17 superfícies com relevo numa imagem de camadas (384 x 384) e o ruído `misturas`. A ordem das camadas é a de `CAMADAS`; superfície nova = função em `arte_relevo.py` e nome no fim da lista.
- **`mundo/pele_do_chao.gd`:** por bloco, 96 x 96 pontos: luz que chega (o pé das coisas escurece), pisado, água, folha caída. Trinta camadas fixas; quem monta o bloco pede uma e quem o larga devolve.
- **Chão (`chao.gdshader`):** 5 leituras de imagem por ponto, 6 dentro de poça ou evento. O sol com sombra é uma segunda passada: conte tudo a dobrar. O carácter da zona (`ZONAS` em `chao.gd`: erva, folha, cascalho, água) vai por ponto em CUSTOM0 e CUSTOM1. **Em float:** em 8 bits, na Compatibility, só o primeiro dos quatro números chega ao sombreador.
- **`mundo/casario_novo.gd`:** a função `_novo_<oque>` faz a peça; `_perto` diz se é a versão cheia (lugar do campo) ou a leve. `_chapa` (lápide, degrau), `_calhau` (do seixo ao penedo), `_tubo` (tronco, raiz, osso), `_monte` (terra). Materiais: os nomes de sempre (`DE_SEMPRE` em `pedreiro_mundo.gd`) ou `r_<camada>`. `_da_terra` põe às paredes o que é de cada povoação.
- **`Locais._vestir`:** o que enfeita cada tipo de lugar. Nada para o passo e tem sorteio próprio: mexer nele não muda caminhos nem lutas.
- **`mundo/ar_do_lugar.gd` + `ar.gdshader`:** um desenho que anda com o Venâncio (folhas, pó, bruma) e um por bloco com lugar ou lanternas. Por baixo dos avisos.
- **`mundo/luz_do_lugar.gd`:** escolhe a paleta (`locais.json`, `imagem.paletas`: paisagem, por cima dela lugar ou povoação, por cima a terra tomada) e anda até lá sem saltos; chegado, deixa de mandar. O `Ceu` mistura com o dia e o evento. `clareira` é a claridade à volta do herói.
- **Rio (`arte/agua.gdshader`):** 2 leituras; a distância à margem vem em UV2.
- **Aviso de golpe:** chega-se 24 cm à câmera no próprio sombreador, sem mudar de lugar na tela, para passar por cima de terra e seixos.
- Roteiros `vale-vivo`, `vale-tomado`, `vale-luta` (e `imagem-*` para as Covas); peso: `medir_primeiro_uso.py --so covas` ou `--so vale` (cada lugar e povoação com 40 vivos).
- As riscas no capuz do Manto **não são sombra**: ficam iguais com a sombra do sol desligada e com o desvio da sombra no extremo. Suspeita, por provar: a malha ou a textura da peça.

- **Resolvido (2026-12-30): descer a nitidez a meio da luta montava sombreadores outra vez.** Com a imagem 3D a 100% a Godot fazia a curva de tom no material (`APPLY_TONEMAPPING`); abaixo disso, à parte. Agora `Ceu` e `Boneco` têm `adjustment_enabled = true`, com os ajustes a 1: a curva é sempre à parte. Medido em `--so retratos,telas`: de 15 programas montados para 0, imagem igual. Custo: uma passagem de ecrã inteiro por quadro também a 100%; por medir num telefone. `scaling_3d_scale = 1.0001` não serve: a Godot vê o mesmo tamanho e desliga a escala. 
- **O que manda é o que chega à placa:** `medir_primeiro_uso.py --so placa` conta no navegador, por quadro, os desenhos, os triângulos e, à parte, as malhas com ossos que a Godot dobra (chamadas que não pintam nada). O contador da Godot, o das fotos do robô, não mostra a passada de profundidade.
- `project.godot`: `driver/depth_prepass/enable=false`. A passada extra desenhava tudo duas vezes. As fotos com e sem são iguais (42 de 84 ao ponto; nas outras só mudam os lacaios, que se sorteiam a cada abertura).
- `arte/juntos.gd`: sombras simples e anéis dos corpos vão num desenho só por palco. Forma igual e repetida nova? `Juntos.por(...)`.

  | Na placa, 320 x 148 | Com a passada | Sem a passada |
  |---|---|---|
  | Moinho, só o exército | 103 desenhos, 129 mil triângulos | 69 e 67 mil |
  | Moinho, 14 vivos, 7 lacaios, 15 corpos | 181 e 474 mil | 114 e 242 mil |
  | Pedralva, os mesmos | 178 e 425 mil | 114 e 219 mil |
  | Mapa aberto no Moinho | 110 e 5 mil, na tela antiga | 55 e 1 mil, na nova |

  Com sombras e anéis um a um seriam mais 36 em cada luta cheia. Os 149 "no Moinho" das linhas de baixo eram o mapa aberto, no contador da Godot, e não o lugar. A coluna da direita já é com as telas do Relicário; vídeo, 109 MB na pior luta com o Venâncio cheio.
- **Com a gente comum em multidão (hordas, bloco 1), na placa, 320 x 148:** Moinho com 14 vivos, 7 lacaios e 15 corpos **96 desenhos e 153 mil triângulos** (eram 114 e 242 mil); Pedralva 96 e 128 mil (114 e 219 mil); só o exército 66 a 71 e 67 a 71 mil.
  O resto é o exército, os chefes e as elites, de corpo inteiro. Vídeo 104,5 MB na pior luta com o Venâncio cheio; nenhum programa montado durante o jogo. Página 47,3 MB (com a cena de medir): as poses assadas somam 1,25 MB e quase não se comprimem, cerca de 0,25 por modelo.
- **Com as hordas (bloco 2), na placa:** Pedralva com 7 lacaios e 16 corpos, **24 vivos: 101 desenhos e 153 mil triângulos; 40 vivos: 111 e 209 mil**. Moinho com 40: 104 e 206 mil. Nenhum programa montado, em 60 trechos de jogo a sério. **Vídeo 121,8 MB** (eram 104,5; teto 125): é agora o limite mais apertado, e cada modelo de corpo inteiro ou de multidão pede perto de 2 MB.
- **Vídeo, depois do bloco 3** (pior luta, Venâncio cheio; contador da Godot): **118,6 MB** na janela pequena de sempre (eram 121,8) e **157,0** numa tela de celular de 844 x 390 a 2 pontos, com 34 de letras a 27. A janela pequena escondia metade do peso das letras: medir também com `LARGO=844 ALTO=390 PONTOS=2` à frente do comando. O contador **não inclui o mapa de sombra**. Duas poupanças:
  - **Sombra: 24 MB.** A Godot na web usa um mapa de 4096 (32 MB), também no celular: só o aplicativo recebe o menor. Com 2048 (`project.godot`) não se distingue a 3 vezes de zoom (`horda/fotos/sombra-4096-e-2048.jpg`).
  - **Letras:** cada tamanho, por fonte e por contorno, ocupa uma folha inteira na placa, de 0,1 a 1 MB. Eram 23 tamanhos só nos títulos; agora são oito (`Estilo.DEGRAUS`), e o que se pede vai ao mais perto. **Texto novo:** `rotulo`, `por_letra` ou `corpo`; em desenho à mão, um dos oito, com contorno 8.
  `medir_primeiro_uso.py --so memoria` lista as imagens que estão na placa por tamanho, e as folhas de letras.
- **Página 46,2 MB**, com os nove novos: poses mais leves pouparam 0,85 MB e as imagens grandes do Relicário, que iam sem perda, perto de 3 MB (`interface/pecas/*.jpg.import`; a chapa ficou sem perda, porque o grão se perdia).
- Um golpe em 40 pessoas, no computador: Sopro (apanha 25) 2,7 a 3,1 ms, Ofício 3,5, 25 quedas de uma vez 4,3 a 4,7. O Estalar está em `medir_golpe.tscn`: até aqui só a primeira das doze vezes estourava, por causa do limite por segundo.
- **Regras por passo, sem placa, no computador:** 1,2 ms com 14 vivos, 1,6 com 24, 2,4 com 40, 3,4 com 60.
- Um golpe em 20 pessoas (`medir_golpe.tscn`, no computador, sem placa): Sopro 1,8 ms (era 2,8), Ofício 1,9 (3,7), Estalar 2,5 (4,1), 13 quedas de uma vez 2,4 (7,7).
- Pior quadro permitido (roteiro `peso`, 7 lacaios de malhas misturadas e 8 inimigos): **96 desenhos, 129 mil triângulos, 125 MB de vídeo**. Com o Venâncio cheio: 120, 204 mil e 155.
- Os 330 a 360 desenhos no primeiro quadro depois de fechar e abrir o jogo eram a folha dos botões (`caras.gd`), desenhada uma vez por cena: o robô só desenha nas fotos, e contava-a.
  `robo.gd` agora desenha um quadro antes de contar, sempre que a cena é outra.
- Com o Transbordo na praça de Pedralva (roteiro `peso-transbordo`): 102 desenhos, 131 mil triângulos, 8 inimigos e 7 lacaios.
- No mosteiro: 63 a 69 desenhos; telas do pátio, até 88; bolsa, 104 a 109; armadura inteira de Cova ou Finados em luta, até 117 e 84 mil triângulos.
- Página: **32,9 MB** (era 38,2 e, antes do webp, 46,7; teto 50, meta 42). O que segura: Venâncio leve, `--enxuto` (sem malhas de longe e de sombra) e `addons/pagina_leve`, só no pacote exportado:
  as imagens do elenco (corpos e gente: cor e emissão até 512, resto até 256; peças de kit: cor 256, brilho 128, e relevo 128 em braços, pernas e pés) e as da multidão vão em Basis Universal ETC1S. Pesam no pacote o que o webp pesava e na placa ficam comprimidas: 512 de cor são 0,33 MB, contra 1,33.
  - Quem comprime é o `basisu` 1.60 (`estudio-jogos/setup.py` compila-o da fonte, 1 min 20 s, só na primeira vez); o da Godot só faz a qualidade grande, quatro vezes mais pesada na página. O resultado fica em `estudio-jogos/saida/apertadas/`: primeira exportação 3 min 20 s, as seguintes menos de 1 min.
  - Ao abrir vira o que o aparelho tiver: BC7 no computador, ASTC no iPhone e Android, ETC2 nos mais velhos. A Godot dá o ETC2 por certo; se faltar, `estudio-jogos/web/sem-formato.js` abre a imagem antes da placa (163 MB, como antes, em vez de preto).
  - O chão (`mundo/relevo/`) não: os três canais dizem coisas diferentes e o ETC1S mistura-os em quadradinhos, para poupar só 3,4 MB.
  - Fotografar os quatro casos: `ESCONDE=s3tc,rgtc,bptc[,astc[,etc]] medir_primeiro_uso.py --so covas,retratos --sem-exportar --rodada=-2`. `retratos` tira a mesma cena com cada nitidez e de perto.
- **Memória de vídeo na página, medida na etapa 2a: 131,6 MB** (94,1 de imagens), acima do nosso teto de 125 (**resolvido: 94, linha seguinte**). O jogo da B3 já dava 131,0 pela mesma medida; os 104,8 abaixo são de antes das armaduras novas, da Aldara e do Rui. O Ofício e as Lendárias somam 0,6. Falta emagrecer.
- **92,8 a 93,9 MB (60 de imagens) na pior luta com Transbordo; até 95,7 com o Venâncio cheio.** As cinquenta peças de kit ficavam todas na placa: 40 MB de imagens e 7 de malhas. Agora `Dados.peca(id)` lê a peça ao vestir e ela sai ao despir; `Aquecimento.vistos` guarda uma cópia do material com imagens de um ponto, que segura o sombreador e não a imagem. Nenhuma imagem encolheu. Vestir pela primeira vez não monta programa (`--so pecas`). Peça nova já não pesa no vídeo, só na página.
- Etapa 2b: 112 desenhos e 132 mil triângulos na pior luta, 149 no Moinho (igual), vídeo 96,9 MB na pior luta e 98,6 com o Venâncio cheio; nenhum programa montado na primeira vez de nenhuma habilidade nova (`medir_primeiro_uso.py --so novas`).
- Página da etapa 2a: **34,4 MB** (35,0 com os testes, a que se mede). Com o Ofício ligado: 112 desenhos no pior quadro, 149 no mapa do Moinho (igual a sem ele), e nenhum programa montado na primeira vez (`medir_primeiro_uso.py --so oficio`).
- **Covas dos Roçadores com 40 de pé, 844x390 a 2 pontos:** 126 MB no contador da Godot (eram 163,5), nitidez inteira; teto 165. O que resta, do maior para o menor: letras 26, painéis e peças da interface 22, malhas 32, alvos de desenho 37 (com a nitidez a 70%, 32), imagens de personagem 13, sombra 8 (fora do contador), chão 4,5.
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
7. **Esforço, por partes** (medido em sessões de trabalho do Programador, não em datas): a) exportar vários `.pck` e a página ir buscá-los com o jogo a correr: 1 bloco; b) `Aquecimento.modelos()` e `inimigos()` por região, com a tela de viagem a aquecer o que chega e `Dados.precisar` a soltar o que ficou: 1 bloco; c) save que pede pacote ausente, sem rede, versão trocada, e testes: meio bloco; d) mudar o vale para a primeira "região": meio bloco. Ao todo 3 blocos.
8. **O que se ganha:** a página que abre deixa de crescer. Cada região nova custa só a quem lá vai: 6 tipos de multidão (1,3 MB), um chefe e dois elites de corpo inteiro (2,6 MB) e cenário, perto de 5 a 6 MB.
9. **Riscos:** memória: no iPhone o pacote ocupa o dobro enquanto se junta (medir primeiro com um de 6 MB); o que chega e não passa pelo aquecimento monta programas no meio da luta; `user://` pode ser apagado pelo navegador (baixar outra vez, nunca dar erro); recurso partilhado por duas regiões tem de ficar na base (o exportador deve acusar); dois pacotes de versões diferentes na mesma página.
10. **Prova barata antes de decidir:** um pacote só, com os corpos inteiros de Egas, Soeiro e Senhorinha (2,6 MB), pedidos ao entrar em Vilar, num iPhone e num Android a sério.
Primeiro candidato: os níveis 4 a 6 do Venâncio, perto de 6 MB, que ainda não caem no jogo. Reserva: motor em xz pouparia 3,5 MB, mas pede um decodificador na página.

- **Página 36,4 MB (02/01; eram 48,8):** Brotli, recursos por comprimir dentro do pacote, imagens. O que se fez e quanto deu: `estudio-jogos/guias/peso-da-pagina.md`. Pintura que enche o ecrã vai sem degraus (`mipmaps/generate=false`); folha de peças vai com eles.
- **Folhas da interface (31/12):** `luta.png` e `itens.png` iam sem perda e levaram a página a 50,3 MB. Em webp a 92 a página volta a 47,6 MB, sem diferença visível a dobro do tamanho. Folha nova da interface: `compress/mode=1`, `lossy_quality=0.92`, e o `.import` entra no git com `git add -f`.

## Andar liso e chão nítido (queixa do usuário, 2027-01-01)
- **Interpolação de física ligada** só nos `Lutador` (`_init`); o que trazem por dentro fica de fora, e a cena toda também (`principal.gd`). Quem segue ou copia um corpo a cada quadro lê `get_global_transform_interpolated()`: câmara, `AtorDeLote.escrever`, `Juntos`. Medir: `testes/medir_suave.tscn` com `--fixed-fps 100` (o passo por quadro fugia 80% da média; agora é constante).
- **Mudar de lugar** mais de 1,5 m num passo não se interpola (`SALTO_M`).
- **Nitidez automática** em ecrã denso: até 2,4 milhões de pontos e nunca menos de 1,4 (`horda.json`). Com 1 milhão, um celular de 3,8 milhões desenhava metade da largura e o chão borrava a andar.
- **O aro do herói** obedece à profundidade: o corpo tapa-o.

## Atualizar sozinho (só no APK; `nucleo/arranque.gd`, `nucleo/atualizador.gd`)
- **Quem faz o quê:** `Atualizador` (chamado na tela de início) lê `versao.json`, confere a assinatura, baixa para uma vaga livre, confere tamanho e sha256 e avisa `TelaDeInicio.avisar`. `Arranque` decide na abertura seguinte que jogo se abre. `atualizacao.json` (versão, motor, endereço, chave pública) só existe dentro do APK: sem ele, como na web, nada disto corre.
- **Porquê assim:** a Godot oficial recusa `--main-pack` fora do APK (`main.cpp`, `disable_path_overrides` ligado nos modelos). Mas lê e monta os autoloads um a um, e `load_resource_pack` refaz a lista de classes: se o primeiro autoload puser o pacote no seu `_init`, tudo o que vem depois (autoloads, classes, cena, dados) já é do pacote.
- **O que um pacote não troca:** a Godot, o `project.godot` e o próprio `arranque.gd`. Estão no `motor`; se mudam, pede APK novo. `arranque.gd` não pode citar nenhuma classe do jogo: ficava a do APK. Ficheiro apagado numa versão nova continua à vista se o APK o tinha.
- **Volta atrás:** `estado.json` fica com `arrancando` até a tela de início se desenhar. Se na abertura seguinte ainda lá está, essa versão vai para `ruins` e abre a do APK. Fechar nos primeiros 20 s, ainda a carregar, perdoa-se uma vez.
- **Onde fica:** no Android em `no_backup/atualizacao`, fora da cópia do Google (limite de 25 MB, que o pacote estourava e levava o jogo salvo atrás). Lá `DirAccess.*_absolute` com caminho do sistema é recusado: usar sempre `user://../` e `DirAccess.open("user://").rename`.
- **Na luta não baixa** (`CALMA_S` em `principal.gd`); fora dela, 64 KB por quadro.
- **Provar:** `teste_atualizacao.gd` (a lógica), roteiro `inicio` (o botão) e `provar_atualizacao.py` (rede, pacotes e reabertura, na Godot oficial de Linux).
- **Por provar num Android de verdade:** reabrir sozinho (o código da Godot trata disso, a documentação diz que não faz efeito em celular: por isso o aviso "abra-o você"), a pasta `no_backup`, o https com o certificado do servidor e o peso de baixar.
