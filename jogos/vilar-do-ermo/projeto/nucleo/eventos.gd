extends Node
## Quadro de avisos do jogo. Quem faz acontecer emite; quem se interessa escuta.
## Assim o HUD, o som e as fases não precisam conhecer uns aos outros.

@warning_ignore_start("unused_signal")
signal golpe_acertou(quem: Node3D, alvo: Node3D, dano: int)
signal personagem_morreu(quem: Node3D)
signal jogo_salvo

# pedidos do jogador (botões da tela)
signal botao_apertado(acao: String)
signal botao_solto(acao: String)

# partida
signal partida_comecou(vida: int, maxima: int)
signal venceu(resumo: Dictionary)
signal perdeu(quem: String)

# Venâncio
signal vida_mudou(vida: int, maxima: int, escudo: int)
signal mana_mudou(mana: int, maxima: int)
## Quantos goles há, quanto falta para o próximo voltar e quanto leva cada um.
signal pocoes_mudaram(quantas: int, cargas: int, falta_s: float, toda_s: float)
signal bebeu(quem: Node3D, cura: int)
signal esquivou(quem: Node3D)
signal venancio_ferido(quanto: int)
signal contas_mudaram(ocupadas: int)
signal contas_maximas(total: int)
## Uma queda devolveu vida, por atributo de peça.
signal roubou_vida(de: Vector3, quanto: int)
## Ouro que entrou. `calado` = as moedas miúdas, que não se anunciam.
signal ferro_ganho(quanto: int, onde: Vector3)
signal ouro_ganho(quanto: int, onde: Vector3, calado: bool)
## Ao pé da Aldara, do Rui ou do baú ("aldara", "rui", "bau"), tocou no botão.
signal patio_abriu(quem: String)
## Um gesto da gente do pátio que se ouve (o malho do Rui).
signal no_patio_soou(som: String, onde: Vector3)
## A Guarda dele ligou (segundos que dura) ou acabou (0).
signal guarda_ligou(segundos: float)
## Uma queda deu mana.
signal abate_deu_mana(de: Vector3, quanto: int)
## O que dá para fazer agora: a tela apaga os botões que não servem.
signal opcoes_mudaram(erguer: bool, colher: bool)
signal recusou(acao: String)
## Porque o botão não valeu, em duas palavras.
signal recusou_porque(acao: String, diz: String)
signal golpe_no_ar(quem: Node3D)
## A lâmina de um golpe que varre (`a_vista`) começou a correr: é agora que o ar se ouve, e não quando ele arma o golpe.
signal golpe_varreu(quem: Node3D)
## O golpe pesado dele bateu no chão, acertasse ou não em alguém.
signal golpe_no_chao(onde: Vector3)
signal lacaio_golpeou(quem: Node3D)
signal habilidade_saiu(nome: String, onde: Vector3)
signal tocou_campainha(onde: Vector3)
signal lacaio_erguido(onde: Vector3)
signal chamado_falhou(onde: Vector3)
## Um corpo virou mana.
signal corpo_recolhido(de: Vector3, quanto: int)

# habilidades
signal habilidade_pode(nome: String, sim: bool)
signal recarga_comecou(nome: String, segundos: float)
## Um efeito devolveu recarga: quanto ainda falta.
signal recarga_mudou(nome: String, falta: float)
## A recarga acabou na tela.
signal habilidade_pronta(nome: String)
signal sopro_saiu(quem: Node3D, alcance: float, cone: float, elemento: String)
## Uma vela cravada (`VelaPosta`): acendeu, atirou uma chama, tombou (raio 0 = só se apagou).
signal vela_cravada(vela: RefCounted)
signal vela_atirou(de: Vector3, em: Vector3, elemento: String)
## Uma vela cravada queima logo quem está à volta dela.
signal vela_acendeu(onde: Vector3, raio: float, elemento: String)
## O raio da Corrente foi de um a outro.
signal corrente_saltou(de: Vector3, em: Vector3)
signal vela_tombou(vela: RefCounted, raio: float)
## As chamas de várias pessoas saem delas de uma vez.
signal chamas_apagadas(onde: Array[Vector3], para: Vector3)
## O chão que o Estalar deixou a arder.
signal chao_ardeu(onde: Vector3, raio: float, segundos: float)
## O Tenebrário: quantas velas tem acesas na mão, e as sete sopradas de uma vez.
signal fagulhou(quem: Node3D, elemento: String)
signal velas_da_arma(quem: Node3D, acesas: int)
signal tenebrario_soprou(quem: Node3D, raio: float, em_frente: bool)
signal trevas_acenderam(quem: Node3D, velas: int)
signal vela_apagou(onde: Vector3, restam: int, raio: float)
signal trevas_calaram(segundos: float)
signal trevas_estrondo(onde: Vector3, raio: float)
signal trevas_acabaram(ate_ao_fim: bool)
signal girou(quem: Node3D, raio: float)
signal exercito_avancou(onde: Vector3, raio: float, segundos: float)
signal critico(alvo: Node3D)
signal estado_pegou(alvo: Node3D, estado: String)
signal queimou(alvo: Node3D, quanto: int)
signal sangrou(alvo: Node3D, quanto: int)
## O gelo de alguém partiu-se: os cacos correm até `raio`.
signal gelo_partiu(onde: Vector3, raio: float)
signal pira_acendeu(onde: Vector3, raio: float)
signal cova_abriu(onde: Vector3)
## A Puxada: quem estava a até `raio` vem para a cova.
## Quantos corpos o jogador pode estourar daqui (só quando muda).
## A Besta do Ossário: ergueu-se; o peso dela no chão; o punho que bate (raio = até onde fere, punho = onde bate); desfez-se; caiu para a frente.
signal besta_ergueu(quem: Node3D, besta: Node3D)
signal besta_tremeu(onde: Vector3, forca: float)
signal besta_pisou(centro: Vector3, raio: float, punho: Vector3, pegou: int)
signal besta_rugiu(quem: Node3D, raio: float, segundos: float)
signal besta_caiu(onde: Vector3)
signal besta_desabou(de: Vector3, ate: Vector3, meia: float)
signal corpos_a_mao(quantos: int)
signal cova_puxou(onde: Vector3, raio: float)
signal lamina_saiu(lamina: Node3D)
signal estilhaco_saiu(lasca: Node3D)
## O tiro da Varinha: sai da ponta, e cada pessoa em que acerta. forte = o quarto, que atravessa.
signal tiro_saiu(onde: Vector3, forte: bool, cor: Color)
signal tiro_pegou(onde: Vector3, rumo: Vector3, forte: bool, cor: Color)
## A bola do Cajado. raio 0 = acabou sem pegar ninguém.
signal bola_saiu(onde: Vector3, cor: Color)
signal bola_rebentou(onde: Vector3, raio: float, cor: Color)
signal estilhaco_pegou(onde: Vector3, rumo: Vector3)
signal lacaio_estourou(onde: Vector3, raio: float)
signal cortejo_erguido(onde: Vector3, raio: float)

# vila
## Golpe perigoso a caminho: a área no chão, quanto falta para acertar.
signal golpe_anunciado(quem: Node3D, alcance: float, cone: float, segundos: float)
## Golpe em linha reta a caminho (vara, flecha): de quantos a quantos metros dele, meia largura, quando a mira trava e quando acerta.
signal risco_anunciado(quem: Node3D, de: float, ate: float, meia: float, trava: float, segundos: float)
## O chefe vai correr em linha reta para quem está longe.
signal investida_anunciada(quem: Node3D)
## A flecha saiu do arco.
signal flecha_saiu(flecha: Node3D)
## A pá varreu e jogou gente para trás.
signal pa_varreu(onde: Vector3)
signal agarrou(alvo: Node3D)
signal chefe_chegou(quem: Node3D)
signal pediu_ajuda(quem: Node3D)
signal grupo_percebeu(id: String)
## Mais gente de um bando, junta, de outro lado.
signal onda_entrou(id: String, onde: Vector3)
## Ruído no mato: daqui a pouco sai gente dali.
signal mato_mexeu(onde: Vector3)
signal lamina_presa(onde: Vector3)
signal golpe_na_lamina_presa(onde: Vector3)
## O golpe dele pegou alguém coberto pelos vizinhos, na linha fechada: vale menos.
signal golpe_na_guarda(onde: Vector3)
signal tranqueira_abriu(id: String)
## O Venâncio bateu na lenha: não adianta.
signal tranqueira_ferida(id: String, onde: Vector3, parte: float)
signal ordem_anunciada(quem: Node3D, raio: float, segundos: float)
signal ordem_dada(onde: Vector3, raio: float)
signal nome_anunciado(quem: Node3D, raio: float, segundos: float)
signal nome_soltou(onde: Vector3)
## A Rezadeira começou a curar os seus; e curou estes.
signal cura_anunciada(quem: Node3D, raio: float, segundos: float)
signal curou(quem: Array[Node3D])
## Elites de bando. Um círculo no chão avisa por `aviso_s` e depois arde `dura_s` ("brasa") ou rebenta ("estouro").
signal elite_chegou(quem: Node3D)
signal area_anunciada(n: int, que: String, onde: Vector3, raio: float, aviso_s: float, dura_s: float)
signal area_rebentou(onde: Vector3, raio: float)
## Uma só, antes do tempo.
signal area_apagou(n: int)
signal areas_apagadas
signal muro_anunciado(n: int, pontos: Array[Vector3], raio: float, aviso_s: float, dura_s: float)
signal muro_subiu(onde: Vector3)
## Com quem ela reparte o que leva, a partir de agora.
signal elo_mudou(quem: Node3D, com: Array)
## O Capataz caiu e os dele ficaram sem quem mande.
signal bando_sem_mando(onde: Vector3)

# a defesa de cada cidade
## Ela largou a luta e corre até o ferro da eira; parou de correr (caiu, desistiu ou chegou).
signal mensageira_correu(quem: Node3D)
signal mensageira_parou(caiu: bool)
signal ferro_batendo(quem: Node3D, segundos: float)
signal ferro_tocou(onde: Vector3)
## A faixa do golpe junto: quem golpeia (ângulos), e quanto falta para acertar.
signal faixa_acesa(faixa: Dictionary, segundos: float)
signal faixa_apagou
signal laminas_presas(quantas: int, onde: Vector3)
## `por`: "estalar", "capataz" ou "costas".
signal linha_abriu(por: String, onde: Vector3)
signal linha_recuou(onde: Vector3)
signal trincos_bateram(onde: Vector3)
signal emboscada_saiu(de_costas: bool, onde: Vector3)
signal carro_caiu(onde: Vector3)
## Um morto contou: uma linha na tela, e o mapa guarda.
signal noticia(texto: String)

# eventos do mundo (eventos.md)
## Um grande vem aí: a terra já pulsa.
signal evento_avisou(id: String)
signal evento_comecou(id: String)
## O que acontece a meio: "onda", "cacada", "cacada_caiu", "cova", "largou", "fim_perto", "bate", "achou".
signal evento_andou(id: String, que: String)
## `como`: "feito" ou "passou".
signal evento_acabou(id: String, como: String)
signal nomes_soltos(onde: Vector3, quantos: int)
signal fome_encheu
## Ele soltou um: vem assim que o vale lhe der a vez.
signal evento_pedido(id: String)

# as Ondas (sem-fim.md)
## Tocou no meio do adro: a tela da entrada abre.
signal ondas_abriram
## Começa a onda `n` de `de`; n maior que `de` = o chefe.
signal ondas_onda(n: int, de: int)
## Aguentou a onda: quem sobrou foge. `almas` = quanto ela rendeu.
signal ondas_onda_acabou(n: int, almas: int, onde: Vector3)
## Há ofertas na mesa: o jogo espera por ele.
signal ondas_escolha
signal ondas_oferta(id: String)
signal almas_mudaram(total: int, mais: int, onde: Vector3)
## Fora do adro: segundos que lhe restam para voltar (0 = voltou).
signal ondas_fora(segundos: float)
## `como`: "venceu", "caiu" ou "saiu". O chefe cai antes disto: `ondas_venceu`.
## `abriu` = quantos degraus passa a poder jogar a mais.
signal ondas_venceu(onde: Vector3, degrau: int, abriu: int)
signal ondas_acabaram(como: String)

# as masmorras (masmorras.md)
## Tocou na boca da galeria: a tela da entrada abre.
signal masmorra_abriu
## Pisou a sala `n` de `de` e a luta dela começou.
signal masmorra_sala(n: int, de: int)
signal masmorra_sala_vencida(n: int, de: int, onde: Vector3)
signal masmorra_venceu(onde: Vector3)
## Já fora das salas. `como`: "venceu" ou "saiu".
signal masmorra_acabou(como: String)
## Caiu muitas vezes na mesma sala: pode seguir sem a regra da vez.
signal masmorra_oferece
## O chão debaixo dele é outro: uma galeria, ou o vale outra vez.
signal terreno_mudou(regiao: Regiao)

# mundo
signal sino_tocou(onde: Vector3)
signal grupo_vencido(id: String)
## `parte` de 0 a 1; `lacaios` dentro do círculo e quantos faltam para andar no passo certo.
signal dobre_andou(parte: float, ajudantes: int, ele_segura: bool)
signal dobre_acabou(completo: bool)
signal quarteirao_caiu(lugar: String, quarteirao: int)
signal lugar_caiu(lugar: String)
signal vale_tomado
signal item_caiu(item: Dictionary, onde: Vector3)
signal item_pego(item: Dictionary, cabe: bool)
signal foram_para_o_bau(quantas: int)
signal xp_ganha(quanto: int, onde: Vector3)
signal nivel_subiu(nivel: int)
signal heroi_mudou
signal viajou(para: String)
## Escurece em `segundos`, com o preto cheio daqui a `daqui_a`, e clareia sozinho.
signal escureceu(segundos: float, daqui_a: float)
signal voltou
## Caiu outra vez no mesmo lugar: a tela pode oferecer a dificuldade `para`.
signal dificuldade_oferecida(para: String, lugar: String)
signal primeiro_erguido
signal osso_do_marco(onde: Vector3)
## Botão de contexto: "Dobre", "Usar" ou "".
signal uso_mudou(texto: String)
## Há mais de uma coisa a fazer neste Santuário: a tela mostra as opções (`TextosDoSantuario`).
signal santuario_abriu(opcoes: Array[String])
signal lugar_usado(nome: String, premio: String)
## As atividades dos lugares do campo.
signal atividade_comecou(id: String)
## `como`: "feita", "saiu" ou "errou".
signal atividade_parou(id: String, como: String)
## Algo aconteceu num lugar ("cova_acende", "pedra_cai", "porta_abre"...): som e efeito escutam.
signal no_lugar(que: String, onde: Vector3)
## Uma barra em cima de um ponto, enquanto alguém emitir: 0 a 1.
signal andamento(onde: Vector3, parte: float, cor: Color)
signal aviso(texto: String, segundos: float)
## O que importa neste instante da luta: passa à frente de qualquer outro texto.
signal perigo(texto: String, segundos: float)
