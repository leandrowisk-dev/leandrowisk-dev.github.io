extends Node3D
## O jogo: junta a jornada, câmera, tela e som, e cuida de abrir, pausar, escolher, salvar e continuar.
## Métodos sem "_" podem ser chamados pelo robô de testes.

enum Fase { ABERTURA, JOGANDO, PAUSA, MAPA, FICHA, ESCOLHA, VITORIA, AQUECENDO, OPCOES, DERROTA, PATIO, ONDAS }

## Nome de lugar atrasado não serve: ele já está noutro.
const NOME_ESPERA_S := 4.0
## Sem luta há tanto tempo, pode-se baixar uma versão nova.
const CALMA_S := 3.0

## O último "voltar" pediu para sair do aplicativo.
var saiu := false
## A masmorra de que fala a entrada aberta.
var _masmorra_na_entrada := ""

const VER_A_ARVORE := "Ver a árvore"
const JOGAR_A_MASMORRA := "Jogar"
const SEM_A_REGRA := "Seguir sem ela"
const SEM_AS_REGRAS := "Seguir sem elas"
const COM_A_REGRA := "Ficar como está"
const IR_AS_ONDAS := "Ir às Ondas"
const VER_TORMENTOS := "Ver Tormentos"
const VER_METAS := "Ver Missões"
var partida: Jornada
var camera := CameraJogo.new()
var _conta_em := 0.0
var hud := Hud.new()
var controle := Controle.new()
var efeitos := Efeitos.new()
var sons := SonsDoJogo.new()
var seta := SetaDoMundo.new()
var gente: GenteDoMosteiro
var conselhos := Conselhos.new()
var das_metas := AvisoDasMetas.new()
var _peca_dita := ""
var mapa: Mapa
var aquecimento := Aquecimento.new()
var opcoes := Opcoes.new()
var atualizador := Atualizador.new()
var fase := Fase.AQUECENDO
## De onde as opções foram abertas: é para lá que se volta.
var _antes_das_opcoes := Fase.PAUSA
var _tem_salvo := false
## De que herói é o jogo que está montado, e se ainda ninguém o jogou.
var _de_quem := "h1"
var _por_estrear := true
## [dificuldade, lugar]: caiu outra vez no mesmo lugar, e a tela oferece outra assim que clareia.
var _oferta: Array = []
## O que se abre ao fechar os Tormentos: a entrada das Ondas, as Missões ou nada.
var _volta_dos_tormentos := Callable()
var _salvo_ha := 0.0
var _espera_escolha := 0.0
## As opções do Santuário que estão na tela.
var _no_santuario: Array[String] = []
var _lugar := ""
var _regra_salvar: Dictionary = Dados.tabela("rpg")["salvar"]
var _biomas: Dictionary = Dados.tabela("locais")["biomas"]
var _venceu := false
## Com quem ele está a tratar no pátio.
var _com := ""
var _tiros := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(aquecimento)
	add_child(atualizador)
	for acao: Array in [["mapa", KEY_M], ["bolsa", KEY_I]]:
		if not InputMap.has_action(acao[0]):
			InputMap.add_action(acao[0])
			var tecla := InputEventKey.new()
			tecla.physical_keycode = acao[1]
			InputMap.action_add_event(acao[0], tecla)
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # só os corpos (`Lutador`)
	camera.enquadrar_pelas_regras()
	efeitos.camera = camera
	controle.camera = camera
	add_child(camera)  # segue mesmo na pausa, para a abertura já nascer enquadrada
	for no: Node in [controle, efeitos, sons, seta, conselhos]:
		no.process_mode = Node.PROCESS_MODE_PAUSABLE
		add_child(no)
	camera.make_current()
	add_child(hud)
	conselhos.hud = hud
	hud.pediu.connect(_escolher)
	hud.missoes.quer_ir.connect(_ir_ate_la)
	hud.escolha.escolheu.connect(_escolheu_cartao)
	hud.firmar.escolheu.connect(_firmou)
	hud.ondas.jogar.connect(_jogar_ondas)
	hud.ondas.voltar.connect(_voltar_das_ondas)
	hud.ondas.aceitou.connect(_aceitar_oferta)
	hud.ondas.abriu.connect(_abrir_um_bau)
	hud.ondas.acabar.connect(_acabar_as_ondas.bind(false))
	hud.ondas.outra_vez.connect(_acabar_as_ondas.bind(true))
	hud.ondas.quer_tormentos.connect(_abrir_tormentos.bind(_abrir_entrada_das_ondas))
	RitmoDaHorda.travado = Robo.is_processing()
	hud.ondas.ligou.connect(_ligar_tormento)
	hud.opcoes.opcoes = opcoes
	hud.opcoes.fechou.connect(_fechar_opcoes)
	hud.opcoes.quer_inicio.connect(_ao_inicio)
	hud.opcoes.quer_dificuldade.connect(_trocar_dificuldade)
	hud.inicio.jogar.connect(_jogar)
	hud.inicio.quer_opcoes.connect(_abrir_opcoes)
	hud.inicio.quer_atualizar.connect(Arranque.reabrir)
	atualizador.mudou.connect(func() -> void: hud.inicio.avisar(atualizador.novidade))
	hud.inicio.quer_dificuldade.connect(func(id: String) -> void:
		if _por_estrear and hud.inicio.escolhido() == _de_quem:
			partida.trocar_dificuldade(id))
	hud.inicio.trocou.connect(func(id: String) -> void:  # apagado, ou chegado por código: o que está montado já não é dele
		if id == _de_quem:
			_de_quem = "")
	opcoes.mudou.connect(_aplicar_opcao)
	for nome: String in Opcoes.nomes():
		if nome not in ["pocao_automatica", "nitidez"]:  # essas são do jogo que ainda vai nascer
			_aplicar_opcao(nome, opcoes.valor(nome))
	Eventos.santuario_abriu.connect(_abrir_santuario)
	Eventos.patio_abriu.connect(abrir_patio)
	for quem: String in hud.patio:
		(hud.patio[quem] as TelaDoPatio).fechou.connect(_fechou_o_patio)
		(hud.patio[quem] as TelaDoPatio).mexeu.connect(_guardar)
		(hud.patio[quem] as TelaDoPatio).quer_opcoes.connect(_abrir_opcoes)
	_escutar()
	var salvo := Guardar.ler()
	_nova_jornada(salvo)
	_de_quem = Guardar.atual()
	_por_estrear = salvo.is_empty()
	await _aquecer()
	_abertura(not salvo.is_empty())


## Tudo o que ainda vai aparecer passa uma vez por baixo do pano: nada trava na primeira vez, no meio da luta.
func _aquecer() -> void:
	get_tree().paused = true
	hud.jogando(false)
	aquecimento.partida = partida
	aquecimento.efeitos = efeitos
	aquecimento.hud = hud
	aquecimento.mapa = mapa
	if not Aquecimento.depressa:
		await get_tree().process_frame  # o pano aparece antes do trabalho
	await aquecimento.rodar()
	Dados.aqueceu = true


func _escutar() -> void:
	Eventos.tiro_saiu.connect(func(_o: Vector3, _f: bool, _c: Color) -> void: _tiros += 1)
	Eventos.quarteirao_caiu.connect(func(l: String, _q: int) -> void:
		hud.anunciar("Quarteirão vencido" if partida.mundo.faltam(l) > 0 else "Falta quem manda aqui", Estilo.DESTAQUE)
		_guardar())
	Eventos.lugar_caiu.connect(func(l: String) -> void:
		hud.anunciar("%s vencida" % partida.regiao.lugar(l).nome, Estilo.DESTAQUE)
		_espera_escolha = 2.4
		_guardar())
	Eventos.vale_tomado.connect(_vencer)
	Eventos.ondas_abriram.connect(_abrir_entrada_das_ondas)
	Eventos.ondas_onda_acabou.connect(func(_n: int, _a: int, _o: Vector3) -> void: _guardar())
	Eventos.ondas_escolha.connect(_abrir_ofertas)
	Eventos.ondas_acabaram.connect(func(_c: String) -> void:
		_espera_escolha = 0.4
		_guardar.call_deferred())
	Eventos.ondas_fora.connect(func(s: float) -> void:
		if s > float(partida.atividades.ondas.regra()["limite"]["volta_s"]) - 0.1:
			Eventos.perigo.emit("Volte ao adro", 1.4))
	Eventos.masmorra_abriu.connect(_abrir_a_masmorra)
	Eventos.masmorra_sala.connect(func(n: int, de: int) -> void:
		hud.anunciar(partida.atividades.masmorra.nome_da_sala(), Estilo.TEXTO)
		if n == 1:
			var regras := partida.atividades.masmorra.regras()
			Eventos.aviso.emit("São %d salas" % de if regras.is_empty() else " e ".join(regras.map(func(r: String) -> String: return partida.atividades.masmorra.da_regra(r)["nome"])), 3.0)
		_guardar())
	Eventos.masmorra_sala_vencida.connect(func(_n: int, _de: int, _o: Vector3) -> void:
		hud.anunciar("A porta abriu", Estilo.DESTAQUE)
		_guardar())
	Eventos.masmorra_venceu.connect(func(_o: Vector3) -> void:
		hud.anunciar(partida.atividades.masmorra.dela()["vencida"], Estilo.DESTAQUE)
		_guardar())
	Eventos.masmorra_acabou.connect(func(_c: String) -> void:
		_espera_escolha = maxf(_espera_escolha, 1.2)
		_guardar.call_deferred())
	Eventos.masmorra_oferece.connect(_oferecer_sem_a_regra)
	Eventos.trincos_bateram.connect(_mostrar_trecho)
	for s: Signal in [Eventos.evento_comecou, Eventos.evento_acabou, Eventos.evento_pedido]:
		s.connect(func(_a: Variant = null, _b: Variant = null) -> void: _guardar.call_deferred())  # depois de a regra acabar o que estava a fazer
	Eventos.nivel_subiu.connect(func(n: int) -> void:
		hud.voz.esquecer(Voz.Ordem.LUGAR, "Nível ")
		hud.anunciar("Nível %d" % n, Estilo.DESTAQUE))
	Eventos.chefe_chegou.connect(func(quem: Node3D) -> void: hud.anunciar((quem as Lutador).nome, Estilo.TEXTO, 1.9, NOME_ESPERA_S))
	Eventos.perdeu.connect(func(quem: String) -> void: hud.anunciar(_quem_derrubou(quem), Estilo.VIDA_BAIXA.lightened(0.25)))
	Eventos.voltou.connect(func() -> void:
		camera.saltar()
		_guardar())
	Eventos.dificuldade_oferecida.connect(func(para: String, lugar: String) -> void:
		_oferta = [para, lugar]
		_espera_escolha = 0.9)
	Eventos.viajou.connect(func(_p: String) -> void:
		camera.saltar()
		_guardar())
	Eventos.xp_ganha.connect(func(_q: int, _o: Vector3) -> void: _salvo_ha = maxf(_salvo_ha, float(_regra_salvar["a_cada_s"]) - 2.0))
	Eventos.heroi_mudou.connect(func() -> void: _salvo_ha = maxf(_salvo_ha, float(_regra_salvar["a_cada_s"]) - 2.0))  # peça ou ponto: salva logo que der
	Eventos.item_pego.connect(func(i: Dictionary, cabe: bool) -> void:
		_peca_dita = Itens.nome(i)
		Eventos.aviso.emit(_peca_dita if cabe else "Bolsa cheia", 2.0))
	Eventos.lugar_usado.connect(func(nome: String, premio: String) -> void:
		hud.anunciar(premio.left(1).to_upper() + premio.substr(1), Estilo.DESTAQUE, 3.2)
		Eventos.aviso.emit("%s: feito" % nome, 4.0)
		_guardar())
	Eventos.jogo_salvo.connect(func() -> void: _salvo_ha = 0.0)


# --- jornada ---

func _nova_jornada(salvo: Dictionary, dificuldade := Dificuldade.padrao()) -> void:
	if partida:
		remove_child(partida)
		partida.queue_free()
	if mapa:
		hud.remove_child(mapa)
		mapa.queue_free()
	if gente:
		remove_child(gente)  # um passo mais e procurava o herói que já saiu
		gente.queue_free()
	partida = Jornada.nova({"salvo": salvo, "dificuldade": dificuldade})
	partida.meu.bebe_sozinho = roundi(opcoes.valor("pocao_automatica"))
	partida.horda.ritmo.escala_escolhida = opcoes.valor("nitidez")
	_oferta = []
	aquecimento.partida = partida  # outro herói troca a partida
	partida.process_mode = Node.PROCESS_MODE_PAUSABLE
	partida.child_entered_tree.connect(efeitos.vestir_quem_chega)
	hud.heroi = partida.heroi
	add_child(partida)
	efeitos.fardos.masmorra = partida.atividades.masmorra
	efeitos.agua.masmorra = partida.atividades.masmorra
	gente = GenteDoMosteiro.new(partida)
	gente.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(gente)
	hud.de_fora.frade = partida.frade  # só existe depois de entrar em cena
	hud.da_flecha.frade = partida.frade
	hud.convite.frade = partida.frade
	hud.nomes_do_chao.frade = partida.frade
	hud.rotulos_da_sala.masmorra = partida.atividades.masmorra
	hud.nomes_do_chao.despojos = partida.despojos
	hud.do_evento.frade = partida.frade
	hud.seguir(partida)
	AroDeQuem.por(partida.frade)
	for quem: Node in [controle, efeitos, sons]:
		quem.set("frade", partida.frade)
	seta.jornada = partida
	conselhos.jornada = partida
	conselhos.vistos = salvo.get("conselhos", [])
	camera.alvo = partida.frade
	camera.saltar()
	mapa = Mapa.new(partida.mundo)
	mapa.process_mode = Node.PROCESS_MODE_ALWAYS
	mapa.no_livro = true
	hud.add_child(mapa)
	hud.move_child(mapa, hud.missoes.get_index())  # por baixo da barra do Livro
	mapa.fechou.connect(_fechar_mapa)
	mapa.marcou.connect(_marcar)
	mapa.viajou.connect(_viajar)
	mapa.quer_ondas.connect(_ir_ate_la.bind(Ondas.ID))
	mapa.quer_masmorra.connect(_ir_ate_la)
	partida.mundo.entrou_no_local.connect(func(l: Dictionary) -> void: hud.anunciar(l["nome"], Estilo.TEXTO, 1.9, NOME_ESPERA_S))
	_lugar = ""
	_venceu = salvo.get("venceu", false)


## Jogando, ele fica um pouco à esquerda, longe dos botões; com painel aberto, sai de trás dele.
func _enquadrar(com_painel: bool) -> void:
	var em_pe := get_window().size.y > get_window().size.x
	if com_painel:
		camera.desvio = Vector2(0, 3.2) if em_pe else Vector2(3.6, 0.0)
	else:
		# numa tela baixa quem vem de baixo entraria atrás das esferas: ele sobe um pouco
		var baixa := get_viewport().get_visible_rect().size.y < Hud.BAIXA
		camera.desvio = Vector2.ZERO if em_pe else Vector2(0.7 * opcoes.valor("lado"), -0.55 if baixa else 0.0)


## Em pé a tela é estreita: com os mortos na frente, as portas abriam na beirada. A câmera divide o quadro entre ele e a rua.
func _mostrar_trecho(onde: Vector3) -> void:
	var longe := onde.distance_to(partida.frade.position)
	if get_window().size.y > get_window().size.x and longe > 5.0 and longe < 14.0:
		camera.olhar_tambem(onde, 4.0, 0.5, 1.45)


func _parar(nova_fase: Fase, com_painel := true) -> void:
	fase = nova_fase
	get_tree().paused = true
	hud.jogando(false)
	seta.hide()
	_enquadrar(com_painel)


func _comecar() -> void:
	_enquadrar(false)
	camera.distancia = float(Dados.tabela("regras")["camera"]["distancia"])
	partida.frade.ator.process_mode = Node.PROCESS_MODE_INHERIT
	hud.painel.fechar()
	hud.jogando(true)
	fase = Fase.JOGANDO
	get_tree().paused = false


## A abertura apaga o mundo por baixo dela: quem vem a seguir na janela (outra cena) tem de o encontrar aceso.
func _exit_tree() -> void:
	MundoCoberto.descobrir(get_viewport())


## A tela de início, já com o último herói escolhido. O jogo dele está por baixo, pronto: continuar é na hora.
func _abertura(tem_salvo: bool) -> void:
	_tem_salvo = tem_salvo
	_parar(Fase.ABERTURA)
	hud.painel.fechar()
	MundoCoberto.cobrir(get_viewport())
	var recado := ""
	match Guardar.situacao:
		Guardar.Situacao.RECUPERADO:
			recado = "O último salvo não abriu; voltei ao de instantes antes."
		Guardar.Situacao.ESTRAGADO:
			recado = "" if tem_salvo else "O jogo salvo não abriu. Guardei uma cópia."
		Guardar.Situacao.MAIS_NOVO:
			recado = "O seu salvo é de um jogo mais novo que este e está guardado. Feche e abra para atualizar. Se jogar agora, nada será salvo."
	hud.inicio.abrir(recado, partida.dificuldade)
	Arranque.chegou()
	atualizador.procurar()


## Continuar ou começar com o herói deste lugar. Se não é o que está por baixo, monta-se o jogo dele.
func _jogar(id: String, novo: bool, dificuldade: String) -> void:
	if fase != Fase.ABERTURA:
		return
	Som.tocar("toque", -8.0)
	hud.inicio.hide()
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	var salvo := Guardar.trocar_para(id)
	if id != _de_quem or novo != _por_estrear:
		_nova_jornada(salvo, dificuldade)
	elif novo and dificuldade != partida.dificuldade:
		partida.trocar_dificuldade(dificuldade)
	_de_quem = id
	_por_estrear = false
	_tem_salvo = true
	_comecar()
	if partida.heroi.arvore_nova:
		_avisar_da_arvore()


## Uma vez por herói: a árvore dele é outra, e os pontos estão na mão.
func _avisar_da_arvore() -> void:
	partida.heroi.arvore_nova = false
	_parar(Fase.PAUSA)
	hud.painel.abrir("A árvore mudou", Estilo.DESTAQUE, ["Os seus pontos voltaram: %s.\nTrocar é grátis." % TextosDaArvore.pontos(partida.heroi.pontos)] as Array[String],
		[VER_A_ARVORE] as Array[String], ["Continuar"] as Array[String])
	_guardar()


func _pausar() -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	var la_dentro := partida.atividades.masmorra.andando()
	var outros: Array[String] = ["Tela de início", "Opções"]
	if la_dentro:
		outros.push_front(_sair_da_masmorra())
	_parar(Fase.PAUSA)
	var linhas: Array[String] = ["%s, nível %d.\n%s de jogo, %d mortes." % [Dificuldade.nome(partida.dificuldade), partida.heroi.nivel, _relogio(partida.tempo), partida.mortes]]
	linhas.append("O jogo se salva sozinho." if not la_dentro else "Se sair, pode voltar a esta sala depois.")
	if la_dentro:
		linhas.append_array(TextosDaMasmorra.das_regras(partida.atividades.masmorra))
	hud.painel.abrir("Pausa", Estilo.TEXTO, linhas, ["Continuar"] as Array[String], outros)


func _escolher(o_que: String) -> void:
	match o_que:
		"pausar":
			_pausar()
		"mapa":
			_abrir_mapa() if fase == Fase.JOGANDO else _virar_para("mapa")
		"bolsa":
			_abrir_ficha()
		"heroi", "arvore", "missoes":
			_virar_para(o_que)
		"opcoes":
			_abrir_opcoes()
		"fechar":
			_fechar_ficha()
		"Começar", "Continuar", "Voltar":
			if fase == Fase.DERROTA:  # ficou como estava: não se pergunta outra vez neste lugar
				_oferta = []
			_comecar()
		SEM_A_REGRA, SEM_AS_REGRAS:
			_comecar()
			partida.atividades.masmorra.largar_a_regra()
			_guardar()
		COM_A_REGRA:
			_comecar()
		var sair when sair == _sair_da_masmorra():
			_comecar()
			partida.sair_da_masmorra()
		var jogar when jogar in [JOGAR_A_MASMORRA, _continuar_a_masmorra()]:
			_comecar()
			if not partida.jogar_masmorra(_masmorra_na_entrada):
				Eventos.recusou.emit("viajar")
		IR_AS_ONDAS:
			_comecar()
			_abrir_entrada_das_ondas()
		VER_TORMENTOS:
			_comecar()
			_abrir_tormentos()
		VER_METAS:
			_comecar()
			_abrir_ficha()
			_virar_para("missoes")
		VER_A_ARVORE:
			_comecar()
			abrir_arvore()
		"Tela de início":
			_ao_inicio()
		"Opções":
			_abrir_opcoes()
		_:
			if not _oferta.is_empty() and o_que == _mudar_para():
				partida.trocar_dificuldade(_oferta[0])
				_oferta = []
				_comecar()
				_guardar()


# --- opções e dificuldade ---

func _abrir_opcoes() -> void:
	_antes_das_opcoes = fase
	fase = Fase.OPCOES
	hud.painel.hide()
	hud.inicio.hide()
	hud.livro.hide()
	Folhas.virar()
	MundoCoberto.cobrir(get_viewport())
	hud.opcoes.abrir()
	_mostrar_opcoes()


func _mostrar_opcoes() -> void:
	hud.opcoes.atualizar(partida.dificuldade, partida.dificuldade_pedida, _antes_das_opcoes != Fase.ABERTURA, partida.heroi.degrau_aberto() if _antes_das_opcoes != Fase.ABERTURA and partida.atividades.ondas.aberta() else 0)


func _fechar_opcoes() -> void:
	hud.opcoes.hide()
	if _antes_das_opcoes == Fase.PATIO:  # a loja ficou aberta por baixo
		fase = Fase.PATIO
		return
	if _antes_das_opcoes in [Fase.FICHA, Fase.MAPA]:  # veio da engrenagem do Livro: volta à mesma página
		fase = _antes_das_opcoes
		hud.livro.show()
		return
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	if _antes_das_opcoes == Fase.ABERTURA:
		_abertura(_tem_salvo)
		return
	fase = Fase.JOGANDO  # a pausa só se abre a partir do jogo
	_pausar()


## Guarda e volta à abertura, onde se começa outro jogo.
func _ao_inicio() -> void:
	_guardar()
	hud.opcoes.hide()
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	_abertura(true)


func _aplicar_opcao(nome: String, v: float) -> void:
	match nome:
		"musica":
			Som.volume_da_musica(v)
		"efeitos":
			Som.volume_dos_efeitos(v)
		"tremor":
			camera.tremor_vezes = v
		"lado", "tamanho":
			hud.por_botoes(opcoes.valor("lado"), opcoes.valor("tamanho"))
		"letra":
			hud.por_letra(v)
		"nitidez":
			partida.horda.ritmo.escala_escolhida = v
		"quadros":
			hud.mostrar_quadros(v > 0.0)
		"pocao_automatica":
			partida.meu.bebe_sozinho = roundi(v)
	if fase == Fase.OPCOES:
		_mostrar_opcoes()


## Nas opções: vale já, ou quando a luta com o chefe acabar.
func _trocar_dificuldade(id: String) -> void:
	partida.trocar_dificuldade(id)
	_mostrar_opcoes()
	if _antes_das_opcoes != Fase.ABERTURA:
		_guardar()


func _mudar_para() -> String:
	return "Mudar para %s" % Dificuldade.nome(_oferta[0])


## Uma vez por lugar, e nunca no meio de nada: um toque muda, o outro segue como estava.
func _oferecer_dificuldade() -> void:
	_parar(Fase.DERROTA)
	hud.painel.abrir("De volta", Estilo.TEXTO, ["%s resiste bem." % _oferta[1], "Se quiser, mude a dificuldade. Dá para voltar atrás nas Opções."] as Array[String], ["Continuar", _mudar_para()] as Array[String])


static func _relogio(s: float) -> String:
	return "%d min" % ceili(s / 60.0)


# --- mapa, bolsa e escolhas ---

func _abrir_mapa() -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	if partida.atividades.masmorra.andando():
		_pausar()  # o mapa do vale não serve ali, e é na pausa que se sai
		return
	_parar(Fase.MAPA, false)
	MundoCoberto.cobrir(get_viewport())  # o livro cobre tudo: não paga o mundo por baixo
	hud.livro.abrir("mapa", partida.heroi)
	_mostrar_o_mapa()


## Outra aba do Livro, sem voltar ao jogo.
func _virar_para(aba: String) -> void:
	if fase not in [Fase.FICHA, Fase.MAPA]:
		return
	hud.ficha.hide()
	hud.arvore.hide()
	hud.missoes.hide()
	mapa.hide()
	Folhas.virar()
	fase = Fase.MAPA if aba == "mapa" else Fase.FICHA
	hud.livro.abrir(aba, partida.heroi)
	match aba:
		"mapa":
			_mostrar_o_mapa()
		"arvore":
			_mostrar_a_arvore()
		"missoes":
			hud.missoes.abrir(partida)
		_:
			hud.ficha.abrir(partida.heroi)
	hud.livro.atualizar(partida.heroi)


func _ir_ate_la(id: String) -> void:
	if id == Ondas.ID:
		_fechar_ficha()
		_abrir_entrada_das_ondas()
		return
	if Masmorra.do_sinal(id) != "":
		_fechar_ficha()
		_abrir_a_masmorra(Masmorra.do_sinal(id))
		return
	if id == Metas.TORMENTO:
		_fechar_ficha()
		_abrir_tormentos(func() -> void:
			_abrir_ficha()
			_virar_para("missoes"))
		return
	if id == Metas.ARVORE:
		_virar_para("arvore")
		return
	partida.destino = id
	_fechar_ficha()


func _mostrar_o_mapa() -> void:
	mapa.sabido = {}
	for id: String in partida.conquistas:
		mapa.sabido[id] = partida.noticias.no_mapa(id)
	_contar_do_evento()
	mapa.folha.feitos = partida.usados
	for a in partida.atividades.todas:
		mapa.do_campo[a.id] = TextosDosLugares.no_mapa(a, a.id in partida.usados)
	var o := partida.atividades.ondas
	mapa.das_ondas = {"id": o.id_do_lugar(), "degrau": o.degrau_aberto(), "recorde": int(partida.heroi.recordes.get("ondas_almas", 0))} if o.aberta() else {}
	mapa.das_masmorras = TextosDaMasmorra.no_mapa(partida.atividades.masmorra)
	mapa.contas_ganhas = partida.heroi.contas_a_mais()
	mapa.sem_viagem = partida.sem_viagem()
	mapa.abrir(partida.frade.position, partida.frade.global_basis.z, partida.destino)


## O evento de agora na folha, e a Maré na página do mosteiro.
func _contar_do_evento() -> void:
	mapa.do_evento = {}
	mapa.do_mosteiro = []
	mapa.folha.evento = {}
	var ev := partida.regente.agora
	if ev:
		var caixa := Rect2(ev.centro().x, ev.centro().z, 0, 0)
		if ev is Transbordo:
			caixa = partida.regiao.lugar((ev as Transbordo).cidade).retangulo()
		mapa.folha.evento = {"c": Vector2(ev.centro().x, ev.centro().z) if not ev is Transbordo else Vector2(caixa.get_center().x, caixa.end.y + 20.0), "caixa": caixa.grow(float(ev.regra["raio_m"])), "nome": ev.nome(), "relogio": TextosDosEventos.relogio(ev.falta),
			"tinta": Color(0.12, 0.55, 0.42) if ev.grande() else Color(0.55, 0.62, 0.56)}
		mapa.do_evento[EventoDoMapa.ID] = {"nome": ev.nome(), "linhas": TextosDosEventos.no_mapa(ev), "ganha": TextosDosEventos.ganha(ev)}
	if partida.regente.conheceu:
		mapa.do_mosteiro = TextosDosEventos.fome(partida.heroi.fome, int(Dados.tabela("eventos")["fome"]["cheia"]))


static func _conta_regressiva(s: float) -> String:
	return TextosDosEventos.relogio(s)


func _fechar_mapa() -> void:
	_fechar_ficha()


func _marcar(id: String) -> void:
	partida.destino = "" if partida.destino == id else id
	_fechar_mapa()


func _viajar(id: String, depois := "") -> void:
	_fechar_mapa()
	if depois != "":  # a fortaleza por vencer: chega-se ao ponto dele mais perto, e o caminho fica marcado
		partida.destino = depois
	if not partida.viajar(id):
		Eventos.recusou.emit("viajar")


## O Livro abre onde há o que ver: ponto por gastar, a árvore; senão, a bolsa.
func _abrir_ficha() -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	_parar(Fase.FICHA, false)
	MundoCoberto.cobrir(get_viewport())
	_virar_para("arvore" if partida.heroi.pontos > 0 and partida.heroi.novas == 0 else "heroi")


## O robô abre-a numa aba certa.
func abrir_arvore(aba := "") -> void:
	if fase == Fase.JOGANDO:
		_parar(Fase.FICHA, false)
		MundoCoberto.cobrir(get_viewport())
	_virar_para("arvore")
	_mostrar_a_arvore(aba)


func _mostrar_a_arvore(aba := "") -> void:
	hud.arvore.abrir(partida.heroi, partida.pode_refazer(), aba)


func _fechar_ficha() -> void:
	hud.ficha.hide()
	hud.arvore.hide()
	hud.missoes.hide()
	hud.livro.hide()
	mapa.hide()
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	_comecar()


func _abrir_escolha() -> void:
	var p := partida.despojos.pendente
	_parar(Fase.ESCOLHA, false)
	if p.has("encaixe"):
		hud.escolha.abrir_para_onde(partida.heroi)
		return
	if p.has("do_encaixe"):
		hud.escolha.abrir_do_encaixe(p["do_encaixe"], p["itens"], partida.heroi)
		return
	if p.has("do_que_falta"):
		hud.escolha.abrir_do_que_falta(p["itens"], partida.heroi)
		return
	if p.has("evento"):
		hud.escolha.abrir_encaixe(partida.heroi, p["raridade"])
		if p["evento"] == Ondas.ID:
			hud.escolha.do_bau("Peças")
		return
	if p.has("ondas"):
		hud.escolha.abrir_pecas("", p["itens"], partida.heroi)
		hud.escolha.do_bau("Lendário")
		return
	if p.has("devida"):
		hud.escolha.abrir_pecas(partida.regiao.lugar(p["devida"]).nome, p["itens"], partida.heroi, "", 0, true, partida.despojos.ensina())
		return
	var nome := partida.regiao.lugar(p["lugar"]).nome
	hud.escolha.abrir_pecas(nome, p["itens"], partida.heroi, "", int(p.get("ouro", 0)), false, partida.despojos.ensina())


func _abrir_santuario(opcoes: Array[String]) -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	_no_santuario = opcoes
	_parar(Fase.ESCOLHA, false)
	hud.escolha.abrir_santuario(opcoes)


# --- o pátio do mosteiro ---

## A tela de quem está ao pé dele ("aldara", "rui", "bau"). Cobre tudo: não paga o mundo por baixo.
func abrir_patio(quem: String) -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	_com = quem
	_parar(Fase.PATIO, false)
	MundoCoberto.cobrir(get_viewport())
	var fala := partida.mosteiro.receber(quem) if quem in Mosteiro.GENTE else ""
	var guia := conselhos.de_gravar() if quem == "rui" else []
	if not guia.is_empty():
		fala = Conselhos.DE_GRAVAR
	elif quem == "rui":
		fala = conselhos.do_livro(fala)
	(hud.patio[quem] as TelaDoPatio).abrir(partida.heroi, partida.mosteiro, fala)
	if not guia.is_empty():
		(hud.patio["rui"] as TelaDoRui).guiar(guia[0], guia[1])


func _fechar_patio() -> void:
	(hud.patio[_com] as TelaDoPatio).fechar_tela()


func _fechou_o_patio() -> void:
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	_comecar()
	_guardar()
	if _com in Mosteiro.GENTE:
		Eventos.aviso.emit(TextosDoMosteiro.FALAS[_com]["fechar"], 3.5)
	_com = ""


func _escolheu_cartao(i: int) -> void:
	if not _no_santuario.is_empty():
		var qual: String = _no_santuario[i] if i < _no_santuario.size() else ""
		_no_santuario = []
		_comecar()
		partida.fazer_no_santuario(qual)
		return
	if partida.despojos.pendente.has("encaixe"):  # guarda-se antes de mostrar as peças: fechar o jogo não dá outras
		partida.despojos.lendaria_para(Itens.ENCAIXES[i])
		_guardar()
		_abrir_escolha()
		return
	if partida.despojos.pendente.has("evento"):
		partida.despojos.escolher_encaixe(Itens.ENCAIXES[i])
		_comecar()
		_guardar()
		_voltar_aos_baus()
		return
	_comecar()
	partida.despojos.ficar_com(i)  # o último prêmio do vale abre daqui a vitória
	if not partida.despojos.pendente.is_empty():
		_abrir_escolha()
		return
	_guardar()
	_voltar_aos_baus()


# --- as Ondas ---

## A mesa cobre tudo: não paga o mundo por baixo.
func _por_a_mesa() -> void:
	_parar(Fase.ONDAS, false)
	MundoCoberto.cobrir(get_viewport())


func _abrir_entrada_das_ondas() -> void:
	if fase != Fase.JOGANDO or partida.acabou() or not partida.atividades.ondas.aberta():
		return
	_por_a_mesa()
	hud.ondas.abrir_entrada(partida.atividades.ondas, partida.heroi, partida.sem_ondas())


func _fechar_as_ondas() -> void:
	hud.ondas.hide()
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	_comecar()


## Da entrada ou dos Tormentos: volta para onde a tela foi aberta.
func _voltar_das_ondas() -> void:
	var para := _volta_dos_tormentos
	_volta_dos_tormentos = Callable()
	_fechar_as_ondas()
	if para.is_valid():
		para.call()


## `ao_voltar` = o que se abre depois; vazio = o jogo.
func _abrir_tormentos(ao_voltar := Callable()) -> void:
	if fase not in [Fase.JOGANDO, Fase.ONDAS] or partida.acabou():
		return
	_volta_dos_tormentos = ao_voltar
	_por_a_mesa()
	hud.ondas.abrir_tormentos(partida.atividades.ondas, partida.heroi, partida.dificuldade, partida.dificuldade_pedida)


func _ligar_tormento(id: String) -> void:
	partida.trocar_dificuldade(id)
	Som.tocar("tormento", -2.0, 0.0)
	_guardar()
	hud.ondas.abrir_tormentos(partida.atividades.ondas, partida.heroi, partida.dificuldade, partida.dificuldade_pedida)


## Um degrau abriu um Tormento: diz-se uma vez, fora da luta, com o que ele muda.
func _avisar_do_tormento() -> void:
	partida.heroi.tormento_aberto = _tormentos_abertos()
	var id := Dificuldade.maior_tormento(partida.heroi.degrau_aberto())
	_parar(Fase.PAUSA)
	Som.tocar("tormento", 0.0, 0.0)
	hud.painel.abrir("%s aberto" % Dificuldade.nome(id), Estilo.CALOR.lightened(0.2), [TextosDaDificuldade.pecas(id) + ".", TextosDaDificuldade.perigo(id) + ".\nAs cidades vencidas continuam suas."] as Array[String],
		[VER_TORMENTOS, "Continuar"] as Array[String], [], "", TextosDaDificuldade.sinal(id))
	_guardar()


func _tormentos_abertos() -> int:
	return Dificuldade.tormentos().find(Dificuldade.maior_tormento(partida.heroi.degrau_aberto())) + 1


func _jogar_ondas(degrau: int) -> void:
	_fechar_as_ondas()
	if not partida.jogar_ondas(degrau):
		Eventos.recusou.emit("viajar")


func _abrir_ofertas() -> void:
	if fase == Fase.JOGANDO:
		_por_a_mesa()
		hud.ondas.abrir_ofertas(partida.atividades.ondas, partida.heroi)


func _aceitar_oferta(qual: int) -> void:
	_fechar_as_ondas()
	partida.atividades.ondas.escolher(qual)


func _abrir_baus() -> void:
	_por_a_mesa()
	Folhas.soltar()  # duas pinturas grandes: as fotos das peças voltam quando fizerem falta
	hud.ondas.abrir_baus(partida.atividades.ondas, partida.heroi)


## A peça de um baú já tem dono: a mesa volta sem se ver o mundo pelo meio.
func _voltar_aos_baus() -> void:
	if fase == Fase.JOGANDO and partida.atividades.ondas.deve() and partida.despojos.pendente.is_empty():
		_abrir_baus()


func _abrir_um_bau(qual: String) -> void:
	if not partida.abrir_bau_das_ondas(qual):
		return
	Som.tocar("bau", 0.0, 0.03)
	Som.tocar("moedas" if qual == "ouro" else "achado", -2.0, 0.0)
	_guardar()
	if partida.despojos.pendente.is_empty():
		_abrir_baus()
		return
	hud.ondas.hide()
	MundoCoberto.descobrir(get_viewport(), partida.horda.ritmo.escala())
	_abrir_escolha()


func _acabar_as_ondas(outra: bool) -> void:
	_fechar_as_ondas()
	partida.fechar_ondas(outra)
	_guardar()


## Quem já tinha o vale antes de haver Ondas fica a saber delas, uma vez.
func _apresentar_ondas() -> void:
	partida.heroi.ondas["apresentado"] = true
	_parar(Fase.PAUSA)
	hud.painel.abrir("As Ondas da Ermida se abriram", Estilo.DESTAQUE, ["Cinco ondas, um chefe e quatro baús.", "Jogue quantas vezes quiser."] as Array[String], [IR_AS_ONDAS, "Continuar"] as Array[String])
	_guardar()


func _vencer() -> void:
	if _venceu:
		return
	_venceu = true
	var campas := partida.atividades.ondas.aberta()
	partida.heroi.ondas["apresentado"] = campas
	_parar(Fase.VITORIA)
	var linhas: Array[String] = ["%s de jogo   Nível %d   %d mortes" % [_relogio(partida.tempo), partida.heroi.nivel, partida.mortes],
		"Lugares do campo: %d de %d" % [partida.usados.size(), partida.regiao.locais.lista.size()]]
	var botoes: Array[String] = ["Continuar"]
	if campas:
		linhas.push_front("Vença os degraus delas: abrem Tormentos e pagam peças mais fortes. Não há último degrau.")
		linhas.push_front("E as Ondas da Ermida se abriram.")
		botoes.push_front(IR_AS_ONDAS)
	else:
		linhas.push_front("Nenhum sino toca mais.")
	hud.painel.abrir("O Vale do Ermo é seu", Estilo.DESTAQUE, linhas, botoes, [VER_METAS, "Tela de início"] as Array[String])
	_guardar()


# --- as masmorras ---

func _sair_da_masmorra() -> String:
	return "Sair " + partida.atividades.masmorra.dela()["de"] if partida else ""


func _continuar_a_masmorra() -> String:
	return "Continuar " + partida.atividades.masmorra.dela()["em"] if partida else ""


## O que o espera lá dentro, e um botão. `qual` = "": a da boca em que ele está.
func _abrir_a_masmorra(qual := "") -> void:
	if fase != Fase.JOGANDO or partida.acabou():
		return
	var m := partida.atividades.masmorra
	if qual != "":
		m.escolher(qual)
	_masmorra_na_entrada = m.qual
	var falta := partida.sem_masmorra()
	var botoes: Array[String] = []
	if falta == "":
		botoes.append(JOGAR_A_MASMORRA if int(m.partida().get("sala", 0)) == 0 else _continuar_a_masmorra())
	var menores: Array[String] = ["Voltar"]
	if botoes.is_empty():
		botoes.append(menores.pop_back())
	_parar(Fase.PAUSA)
	hud.painel.abrir(m.dela()["nome"], Estilo.DESTAQUE, TextosDaMasmorra.da_entrada(m, falta), botoes, menores)


## Três quedas na mesma sala: uma pergunta, uma vez.
func _oferecer_sem_a_regra() -> void:
	if fase != Fase.JOGANDO:
		return
	_parar(Fase.PAUSA)
	hud.painel.abrir("Está difícil?", Estilo.TEXTO, TextosDaMasmorra.das_regras(partida.atividades.masmorra) + (["Pode seguir sem isto. O prêmio é o mesmo."] as Array[String]), [SEM_A_REGRA if partida.atividades.masmorra.regras().size() < 2 else SEM_AS_REGRAS] as Array[String], [COM_A_REGRA] as Array[String])


## O que é certo no baú já foi pago; falta dizer que poder fica mais forte. Com todos cheios, ou sem nenhum, fecha-se sozinho.
func _abrir_o_firmar() -> void:
	var m := partida.atividades.masmorra
	if Firmar.tudo_cheio(partida.heroi):
		_firmou("")
		return
	_parar(Fase.ESCOLHA, false)
	hud.firmar.abrir(partida.heroi, m.pontos())


func _firmou(id: String) -> void:
	var diz := partida.atividades.masmorra.firmar(id)
	_comecar()
	Eventos.aviso.emit(diz, 3.0)
	_guardar()


# --- salvar ---

func _guardar() -> void:
	if fase in [Fase.ABERTURA, Fase.AQUECENDO] or fase == Fase.OPCOES and _antes_das_opcoes == Fase.ABERTURA:
		return
	var d := partida.to_dict()
	d["conselhos"] = conselhos.vistos.duplicate()
	d["venceu"] = _venceu
	Guardar.gravar(d)


# --- a cada quadro ---

func _process(delta: float) -> void:
	atualizador.calar(fase == Fase.JOGANDO and partida.sem_luta < CALMA_S)
	if fase == Fase.OPCOES:
		if Input.is_action_just_pressed("pausar"):
			_fechar_opcoes()
		return
	if fase == Fase.ONDAS:
		if Input.is_action_just_pressed("pausar") and hud.ondas.modo in [TelaDasOndas.Modo.ENTRADA, TelaDasOndas.Modo.TORMENTOS]:
			_voltar_das_ondas()
		return
	if fase == Fase.PATIO:
		if Input.is_action_just_pressed("pausar"):
			_fechar_patio()
		return
	for par: Array in [["pausar", Fase.PAUSA, _pausar, _comecar], ["mapa", Fase.MAPA, _abrir_mapa, _fechar_mapa], ["bolsa", Fase.FICHA, _abrir_ficha, _fechar_ficha]]:
		if Input.is_action_just_pressed(par[0]):
			if fase == Fase.JOGANDO:
				(par[2] as Callable).call()
			elif fase == par[1]:
				(par[3] as Callable).call()
	if fase in [Fase.FICHA, Fase.MAPA] and Input.is_action_just_pressed("pausar"):
		_fechar_ficha()
		return
	if fase != Fase.JOGANDO:
		return
	_contar_a_volta(delta)
	_salvo_ha += delta
	if _salvo_ha >= float(_regra_salvar["a_cada_s"]) and partida.pode_guardar():
		_guardar()
	_espera_escolha -= delta
	var firma_antes := (partida.despojos.pendente.has("encaixe") or partida.despojos.pendente.has("do_que_falta")) and partida.atividades.masmorra.deve()  # no Celeiro e na Cisterna, firma-se primeiro
	if not partida.despojos.pendente.is_empty() and not firma_antes and _espera_escolha <= 0.0 and not partida.acabou():
		_abrir_escolha()
		return
	if partida.atividades.masmorra.deve() and _espera_escolha <= 0.0 and not partida.acabou():
		_abrir_o_firmar()
		return
	if not _venceu and partida.mundo.vale_inteiro() and _espera_escolha <= 0.0:  # save antigo: a que ele tinha perdido conta como vencida
		_vencer()
		return
	if partida.atividades.ondas.deve() and _espera_escolha <= 0.0 and not partida.acabou():
		_abrir_baus()
		return
	if _venceu and partida.atividades.ondas.aberta() and not partida.heroi.ondas["apresentado"] and partida.pode_guardar() and _espera_escolha <= 0.0:
		_apresentar_ondas()
		return
	if _tormentos_abertos() > partida.heroi.tormento_aberto and not partida.atividades.ondas.andando() and partida.pode_guardar() and _espera_escolha <= 0.0:
		_avisar_do_tormento()
		return
	if not _oferta.is_empty() and _espera_escolha <= 0.0 and not partida.acabou():
		_oferecer_dificuldade()
		return
	das_metas.passo(delta, partida, hud)
	if Engine.get_process_frames() % 6 == 0:
		_dizer_onde()


func _dizer_onde() -> void:
	var c := Vector2(partida.frade.position.x, partida.frade.position.z)
	var l := partida.regiao.lugar_em(c)
	var texto: String = _biomas[partida.regiao.paisagem_em(c)]["nome"]
	if partida.atividades.masmorra.andando():
		texto = partida.atividades.masmorra.nome_da_sala() if partida.em_luta_de_chefe() else "%s: %d de %d" % [partida.atividades.masmorra.nome_da_sala(), partida.atividades.masmorra.sala + 1, partida.atividades.masmorra.quantas()]
	elif l:
		texto = l.nome
	elif not partida.mundo.local_atual.is_empty():
		texto = partida.mundo.local_atual["nome"]
	elif c.distance_to(partida.regiao.inicio) < 20.0:
		texto = "São Romão do Ermo"
	if partida.gume_s > 0.0:
		texto += "   Fio novo +%d%%: %s" % [roundi(partida.gume_pct), _conta_regressiva(partida.gume_s)]
	hud.dizer_onde(texto)
	hud.dizer_objetivo(_objetivo(l))
	var agora := l.id if l else ""
	if agora != _lugar:
		_lugar = agora
		if l and partida.tempo > 1.0:
			hud.anunciar(l.nome, Estilo.DESTAQUE if partida.mundo.tomado(l.id) else Estilo.TEXTO, 1.9, NOME_ESPERA_S)
	var conquista := partida.conquista_aqui()
	if conquista and conquista.etapa in [Conquista.Etapa.DOBRE, Conquista.Etapa.DOBRANDO]:
		efeitos.mostrar_praca(conquista.praca(), float(conquista.planta.regra["dobre"]["raio"]))
	else:
		efeitos.mostrar_praca(Vector3.INF, 1.0)


## Uma linha com o que falta fazer.
func _objetivo(l: Planta) -> String:
	if not partida.comecou:
		return ""
	var a := partida.atividades.aqui()
	if a and a.estado != Atividade.Estado.FEITA:
		return a.frase()
	var ev := partida.regente.agora
	if ev and ev.dentro(partida.frade.position) and TextosDosEventos.objetivo(ev) != "" and (l == null or partida.mundo.tomado(l.id)):
		return TextosDosEventos.objetivo(ev)
	if l and partida.conquistas.has(l.id) and not partida.mundo.tomado(l.id):
		var c: Conquista = partida.conquistas[l.id]
		match c.etapa:
			Conquista.Etapa.QUARTEIROES:
				var q := l.quarteirao_em(Vector2(partida.frade.position.x, partida.frade.position.z))
				var restam := 0
				for b: Bando in c.quarteiroes[q]:
					restam += b.restam()
				return ("Quarteirão %d de %d: restam %d" % [q + 1, l.quarteiroes.size(), restam]) if restam > 0 else "Este quarteirão é seu. Siga a seta"
			Conquista.Etapa.CHEFE:
				return "Derrube quem manda aqui"
			Conquista.Etapa.DOBRE:
				return "Toque o dobre no meio da praça"
		return "Segure a praça"
	var id := partida.o_que_importa()
	if id == "":
		return "Vença o degrau %d das Ondas" % partida.heroi.degrau_aberto() if partida.atividades.ondas.aberta() else "O vale é seu"
	return "%s: %d m" % [_nome_de(id), roundi(partida.onde_fica(id).distance_to(partida.frade.position))]


func _nome_de(id: String) -> String:
	if id == EventoDoMapa.ID:
		return partida.regente.agora.nome()
	if id == Jornada.MOSTEIRO:
		return "São Romão do Ermo"
	var l := partida.regiao.lugar(id)
	if l:
		return l.nome
	for q in partida.regiao.locais.lista:
		if q["id"] == id:
			return q["nome"]
	return ""


func _notification(aviso: int) -> void:
	# app fora da tela: salva e o jogo espera
	if aviso in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST] and is_node_ready():
		_guardar()
		_pausar()
	elif aviso == NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready():
		voltar_do_aparelho()


## O "voltar" do Android: fecha o que está por cima, uma coisa de cada vez. No jogo, pausa; só na tela de início sai do aplicativo.
func voltar_do_aparelho() -> void:
	match fase:
		Fase.ABERTURA:
			if not hud.inicio.fechar_o_de_cima():
				_sair()
		Fase.JOGANDO:
			_pausar()
		Fase.PAUSA:
			_escolher("Continuar")
		Fase.OPCOES:
			_fechar_opcoes()
		Fase.FICHA, Fase.MAPA:
			if not (hud.arvore.is_visible_in_tree() and hud.arvore.fechar_a_janela()):
				_fechar_ficha()
		Fase.PATIO:
			for t: TelaDoPatio in hud.patio.values():
				if t.visible:
					t.fechar_tela()
					return
		Fase.ONDAS:  # dos baús e das ofertas não se sai sem escolher
			if hud.ondas.modo in [TelaDasOndas.Modo.ENTRADA, TelaDasOndas.Modo.TORMENTOS]:
				hud.ondas.voltar.emit()


func _sair() -> void:
	saiu = true
	if OS.has_feature("android"):
		get_tree().quit()


# --- o que o robô pode chamar ou conferir ---

func estado() -> String:
	return (Fase.keys()[fase] as String).to_lower()


## Como se o servidor tivesse respondido: "pronta", "instalar" ou "".
func novidade(qual: String) -> void:
	hud.inicio.avisar(qual)


## Alguém prepara um golpe mesmo por baixo do botão de atacar, onde o dedo o tapa.
func golpe_atras_do_botao() -> void:
	var alvo := (hud._botoes["atacar"] as Control).get_global_rect().get_center()
	var camera_dele := get_viewport().get_camera_3d()
	var chao: Vector3 = Plane(Vector3.UP, 1.0).intersects_ray(camera_dele.project_ray_origin(alvo), camera_dele.project_ray_normal(alvo))
	Eventos.golpe_anunciado.emit(_boneco("vizinha", chao * Vector3(1, 0, 1)), 2.0, 90.0, 1.5)


func golpes_escondidos() -> int:
	return hud._escondidos.setas().size()


func pagina_do_livro() -> String:
	return hud.livro.aberta if hud.livro.visible else ""


## O que apareceu na tela ou foi lido do disco sem ter passado pela tela de carregamento.
func sem_aquecer() -> Array[String]:
	return aquecimento.sem_aquecer() if fase != Fase.AQUECENDO else ([] as Array[String])


func dificuldade() -> String:
	return partida.dificuldade


func dificuldade_pedida() -> String:
	return partida.dificuldade_pedida


func opcao(nome: String) -> float:
	return opcoes.valor(nome)


## Cai de vez neste lugar tantas vezes, menos uma: a próxima queda é a que conta.
func ja_caiu_aqui(vezes: int) -> void:
	partida.quedas_em[partida.conquista_em_luta().planta.id] = int(vezes)


func vida() -> int:
	return partida.frade.vida


func mana() -> int:
	return floori((partida.frade as Frade).mana)


func pocoes() -> int:
	return (partida.frade as Frade).pocoes


func escudo() -> int:
	return roundi((partida.frade as Frade).escudo)


func esquivando() -> bool:
	return (partida.frade as Frade).esquivando()


func por_mana(quanto: int) -> void:
	(partida.frade as Frade).mana = 0.0
	(partida.frade as Frade).ganhar_mana(float(quanto))


func gastar_pocoes() -> void:
	(partida.frade as Frade).pocoes = 0
	(partida.frade as Frade).contar_pocoes()


func vida_maxima() -> int:
	return partida.frade.vida_maxima


func lacaios() -> int:
	return partida.contas()


func inimigos() -> int:
	return partida.camponeses.size()


func corpos() -> int:
	return partida.corpos.size()


func nivel() -> int:
	return partida.heroi.nivel


func pecas_no_corpo() -> int:
	return partida.heroi.equipado.size()


func trancadas() -> int:
	return partida.heroi.bolsa.filter(Itens.trancada).size()


func marcadas() -> int:
	return partida.heroi.bolsa.filter(Itens.e_sucata).size()


func pecas_na_bolsa() -> int:
	return partida.heroi.bolsa.size()


func pontos() -> int:
	return partida.heroi.pontos


func chamando() -> bool:
	return partida.frade.ator.acao == "summon"


func golpeando() -> bool:
	return partida.frade.ator.acao == "attack"


## O gesto que se vê, só no instante em que ele faz efeito ("" no resto do tempo): para fotografar o golpe no alto.
func gesto_valendo() -> String:
	var a := partida.frade.ator
	var falta := a.falta_para_o_impacto() if a.acao == "attack" else (0.5 - a.tempo / a.ritmo)
	return a.gesto if a.ocupado() and a.gesto != "" and falta <= 0.03 and falta > -0.12 else ""


## Algum lacaio com a lâmina no meio do golpe.
func lacaio_golpeia() -> bool:
	return partida.lacaios.any(func(l: Lacaio) -> bool: return l.ator.acao == "attack" and absf(l.ator.falta_para_o_impacto()) < 0.03)


## Um corpo à frente dele, para erguer ou colher.
func por_corpo_a_frente() -> void:
	_boneco("restolha", partida.frade.position + partida.frade.global_basis.z * 0.9).apanhar(999, partida.frade)


func corpo_ao_alcance() -> bool:
	return pode_andar() and partida.corpo_perto(partida.frade.position, float(Dados.tabela("regras")["erguer"]["sozinho"]["raio_m"]), true) != null


func pode_andar() -> bool:
	return fase == Fase.JOGANDO and not partida.frade.preso()


func andou() -> bool:
	return partida.frade.position.distance_to(Regiao.em3(partida.regiao.inicio)) > 0.8


func comecou() -> bool:
	return partida.comecou


func inimigo_perto() -> bool:
	return partida.inimigo_perto(5.0)


func luta_cheia() -> bool:
	return partida.camponeses.size() >= 4 and partida.contas() >= 3 and partida.sem_luta < 0.5


func avancando() -> bool:
	return partida.avancando()


func estourou() -> bool:
	return float((partida.frade as Frade).recargas.get("estalar", 0.0)) > 1.2


func conquistas() -> int:
	return partida.mundo.conquistas()


func etapa(lugar: String) -> int:
	return (partida.conquistas[lugar] as Conquista).etapa


func etapa_do_casal() -> int:
	return etapa("casal_do_souto")


func contas() -> int:
	return partida.contas_maximas


func faltam(lugar: String) -> int:
	return partida.mundo.faltam(lugar)


func onde_estou() -> String:
	return _lugar


## Quantas folhas com meta a página Missões mostra.
func metas() -> int:
	return hud.missoes._missoes.size() if hud.missoes.visible else 0


## O aviso da meta cumprida está na tela.
func meta_avisada() -> bool:
	return hud.conselho().begins_with(AvisoDasMetas.CUMPRIDA.trim_suffix("%s"))


func destino_marcado() -> String:
	return partida.destino


func marco() -> String:
	return partida.ultimo_marco


func mortes() -> int:
	return partida.mortes


func uso() -> String:
	return partida.uso_aqui()


func ler_salvo(campo: String) -> bool:
	return Guardar.ler().has(campo)


func perder_vida(quanto: int) -> void:
	(partida.frade as Frade).mudar_vida(-quanto)


## O último golpe: a morte pelo caminho normal.
func matar() -> void:
	partida.frade.apanhar(9999, null)


func dar_niveis(quantos: int) -> void:
	for i in quantos:
		partida.heroi.ganhar_xp(partida.heroi.xp_para_subir() - partida.heroi.xp)


## Uma arma de um tipo ("cajado" ou "pa") e de um elemento ("" = osso), já na mão.
func dar_arma(tipo: String, elemento: String, poder: int) -> void:
	dar_familia("arma", {"pa": "pa_de_cova", "varinha": "varinha_de_osso"}.get(tipo, "baculo"), poder)
	if elemento != "":
		partida.heroi.equipado["arma"]["elemento"] = elemento
		partida.heroi.mudou.emit()


## Uma peça desta família (dados/familias.json), já no corpo.
func dar_familia(encaixe: String, familia: String, poder: int) -> void:
	partida.heroi.guardar(Itens.feita(encaixe, int(poder), familia, "magico"))
	partida.heroi.vestir(partida.heroi.bolsa.size() - 1)


## Uma árvore inteira, pela ordem dos pontos (o "+" no fim compra mais um grau), e a barra que ela leva.
func escrever_arvore(ordem: Array, barra: Array) -> void:
	if partida.heroi.gastos() > 0:
		partida.heroi.raspar()
	for id: String in ordem:
		partida.heroi.escrever(id.trim_suffix("+"))
	for i in barra.size():
		partida.heroi.levar(barra[i], i)
	if hud.arvore.visible:
		hud.arvore.atualizar()


## Um save de versão antiga, dos que os testes guardam, no lugar do de agora; e abre o jogo com ele.
func por_salvo_antigo(nome_dele: String) -> void:
	Guardar.apagar()
	DirAccess.copy_absolute(ProjectSettings.globalize_path("res://testes/%s.json" % nome_dele), ProjectSettings.globalize_path(_regra_salvar["arquivo"]))
	get_tree().paused = false
	get_tree().reload_current_scene.call_deferred()


## Ao pé do marco do mosteiro: ali se troca e se apaga.
func ir_ao_marco() -> void:
	var c := partida.regiao.inicio + Vector2(3.6, -4.2)
	por_em(c.x + 1.5, -c.y)


func escrever_nos(quais: Array) -> void:
	partida.heroi.pontos += 20
	for id: String in quais:
		partida.heroi.escrever(id)


## Um estado para cada um que está em volta, alternados.
func por_estados(um: String, outro: String) -> void:
	for i in partida.camponeses.size():
		(partida.camponeses[i] as Campones).por_estado(um if i % 2 == 0 else outro, 20, partida.frade)


func alguem_com_estado() -> bool:
	return partida.camponeses.any(func(c: Campones) -> bool: return not c.estados.vazio())


func lamina_no_ar() -> bool:
	return partida.get_children().any(func(n: Node) -> bool: return n is LaminaFria and not (n as LaminaFria).is_queued_for_deletion() and (n as Node3D).position.distance_to(partida.frade.position) > 1.6)


func abrir_cova_a_frente() -> void:
	partida.abrir_cova(partida.frade.position + partida.frade.global_basis.z * 2.0, (partida.frade as Frade).regra_de("cova_antiga"), partida.frade)


func estalar_ja() -> void:
	partida.estalar_corpo((partida.frade as Frade).regra_de("estalar"), partida.frade)


## A Corrente ainda tem saltos por dar.
func corrente_no_ar() -> bool:
	return not partida._correntes.is_empty()


func caminhos() -> Array[String]:
	return partida.heroi.caminhos()


func grau_de(no_dela: String) -> int:
	return partida.heroi.grau(no_dela)


func arma_na_mao() -> String:
	return Itens.nome(partida.heroi.equipado["arma"]) if partida.heroi.equipado.has("arma") else ""


## Alguém da vila com este estado agora.
func alguem_com(estado_dele: String) -> bool:
	return partida.camponeses.any(func(c: Campones) -> bool: return c.estados.esta(estado_dele))


## Seis peças lendárias de Poder 60 no corpo, com as linhas que enchem mais a ficha: o pior caso da página do herói.
func vestir_o_mais_cheio() -> void:
	var de := {"arma": ["mana_por_abate", "critico_chance_pct", "roubo_de_vida_pct"], "cabeca": ["custo_menor_pct", "mana_maxima", "recarga_pct"],
		"peito": ["cura_da_pocao_pct", "armadura", "lacaio_vida_pct"], "bracos": ["geracao_de_mana_pct", "velocidade_ataque_pct", "habilidade_pct"],
		"pernas": ["vida_maxima", "armadura", "lacaio_vida_pct"], "pes": ["velocidade_ao_andar_pct", "xp_e_ouro_pct", "recarga_pct"]}
	for e: String in de:
		var extras := {}
		for campo: String in de[e]:
			extras[campo] = snappedf(Itens.faixa(campo, 60).y, 0.1)
		partida.heroi.equipado[e] = Itens.feita(e, 60, "pa_de_cova" if e == "arma" else "garras_do_abismo", "lendario", extras)
	partida.heroi.mudou.emit()


## Uma peça de cada raridade no chão, em fila à frente dele, longe do alcance de apanhar.
func largar_raridades() -> void:
	partida.despojos.no_chao.clear()
	var todas: Array = (Dados.tabela("pecas")["raridades"] as Dictionary).keys()
	for i in todas.size():
		var onde: Vector3 = partida.frade.position + Vector3((i - 1.5) * 1.3, 0, -2.6)
		var item := Itens.sortear(partida.sorte, 20, todas[i])
		item["raridade"] = todas[i]  # `sortear` só promete a mínima
		partida.despojos.largar(item, onde)
		partida.despojos.no_chao[-1]["no"].position = onde + Vector3(0, 0.45, 0)
		partida.despojos.no_chao[-1]["onde"] = onde


## Põe-no diante do chefe da cidade, já de pé.
func chamar_chefe(id: String) -> void:
	vencer_quarteiroes(id)
	ir_para_lugar(id)
	var c: Conquista = partida.conquistas[id]
	c._chamar_chefe()
	partida.levar_para(c.chefes.posto + Vector3(0, 0, 6.0))
	c.chefes.montar()


## Ao pé de "aldara", "rui" ou "bau", do lado da câmera.
func ir_ao_patio(quem: String) -> void:
	partida.comecou = true
	var c := partida.mosteiro.onde(quem) + Vector3(0, 0, 1.3)
	por_em(c.x, -c.z)


## Para fotografar a queda: a tela não escurece.
func sem_escurecer() -> void:
	hud._preto.self_modulate.a = 0.0


func dar_ouro(quanto_ouro: int, quanto_ferro: int) -> void:
	partida.heroi.ouro = int(quanto_ouro)
	partida.heroi.ferro = int(quanto_ferro)


func ouro() -> int:
	return partida.heroi.ouro


func ferro() -> int:
	return partida.heroi.ferro


func pecas_no_bau() -> int:
	return partida.heroi.bau.size()


## Alguma linha paga e ainda por escolher.
func a_escolher() -> bool:
	return (partida.heroi.bolsa + partida.heroi.equipado.values()).any(func(i: Dictionary) -> bool: return not Oficina.a_escolher(i).is_empty())


## Toca na primeira linha que se pode trocar da peça na bancada.
func primeira_linha() -> void:
	var t: TelaDoRui = hud.patio["rui"]
	t._linha = Oficina.trocaveis(t.escolhida)[0]
	t.atualizar()


## Uma armadura inteira no corpo, de verdade: com as linhas dela.
func vestir_armadura(familia: String) -> void:
	for e: String in Itens.ENCAIXES:
		if e != "arma":
			dar_familia(e, familia, 20)


func dar_peca(encaixe: String, poder: int, raridade: String) -> void:
	partida.heroi.guardar(Itens.de_raridade(partida.sorte, encaixe, int(poder), raridade))


## Prende a sorte da partida: o roteiro que escolhe entre sorteados vê sempre os mesmos.
func prender_a_sorte(semente: int) -> void:
	partida.sorte.seed = int(semente)


## Uma armadura inteira e uma arma, pelo id da família. Só o desenho: não muda a ficha.
func mostrar_familias(armadura: String, arma: String) -> void:
	(partida.frade as Frade).mostrar(armadura, arma)


## Uma armadura por encaixe, na ordem cabeça, peito, braços, pernas, pés. Só o desenho.
func mostrar_mistura(cabeca: String, peito: String, bracos: String, pernas: String, pes: String) -> void:
	var de := {"cabeca": cabeca, "peito": peito, "bracos": bracos, "pernas": pernas, "pes": pes}
	for encaixe: String in de:
		partida.frade.ator.equipar(encaixe, Itens.modelo(Itens.feita(encaixe, 10, de[encaixe])))


## A câmera chega perto dele, para conferir as peças. Só nos roteiros.
func ver_de_perto(metros: float, inclina: float, de_que_lado: float) -> void:
	camera.distancia = metros
	camera.inclinacao = inclina
	camera.volta = de_que_lado
	camera.saltar()


## Quantos desenhos o Venâncio pede: um por malha à vista.
func desenhos_dele() -> int:
	return partida.frade.ator.malhas.filter(func(m: MeshInstance3D) -> bool: return is_instance_valid(m) and m.is_visible_in_tree()).size()


## Exército de pé, sem passar pelo começo.
func dar_exercito(quantos: int) -> void:
	partida.comecou = true
	if partida._primeiro:
		partida._primeiro.dormir_de_novo()
		partida._primeiro = null
	partida.definir_contas(maxi(int(quantos), partida.contas_maximas))
	for i in int(quantos):
		partida.nascer_do_marco(partida.cortejo.lugar(i))


## Leva o Venâncio e o exército para um ponto (x, avanço).
func por_em(x: float, avanco: float) -> void:
	partida.levar_para(Vector3(x, 0, -avanco))
	camera.saltar()


func ir_para_lugar(id: String) -> void:
	var c := partida.onde_fica(id)
	por_em(c.x, -c.z)


func ir_para_quarteirao(id: String, i: int) -> void:
	var c: Vector2 = partida.regiao.lugar(id).quarteiroes[int(i)]["c"]
	por_em(c.x + 2.0, -c.y)


## Dá o quarteirão, o chefe ou o lugar por vencido, pelo caminho das regras.
func vencer_quarteiroes(id: String) -> void:
	var c: Conquista = partida.conquistas[id]
	for q: Array in c.quarteiroes:
		for b: Bando in q:
			if b.fase != Bando.Fase.VENCIDO:
				b.dar_por_vencido()
				b.vencido.emit(b)


func vencer_chefe(id: String) -> void:
	var c: Conquista = partida.conquistas[id]
	c.chefes.dar_por_vencido()
	c.chefes.vencido.emit(c.chefes)


func tomar(id: String) -> void:
	vencer_quarteiroes(id)
	vencer_chefe(id)
	var c: Conquista = partida.conquistas[id]
	c.etapa = Conquista.Etapa.TOMADA
	c.dobre_completo.emit(c)


func encher_dobre() -> void:
	var c := partida.conquista_aqui()
	if c:
		c.dobre = 0.97


## Gente parada em volta, para foto e para conferir os botões sem depender da sorte.
## Bonecos em fila, longe do braço: para a lasca atravessar.
func montar_alvos(quantos: int, a_m: float) -> void:
	for i in int(quantos):
		_boneco("ajudante" if i % 2 else "vizinha", partida.frade.position + Vector3(0, 0, -float(a_m) - i * 1.1))


## O Cravo sozinho, longe do Venâncio, que fica sem lacaios: ele investe logo.
func montar_investida(a_m: float) -> void:
	for l in partida.lacaios_de(partida.frade):
		l.apanhar(9999, null)
	var c := _boneco("cravo", partida.frade.position + Vector3(0, 0, -float(a_m)))
	c.parado = false
	c.investida.set("_so", INF)  # como se já tivesse esperado os 4 s


func chefe_investe() -> bool:
	return partida.camponeses.any(func(c: Campones) -> bool: return c.estado == Campones.Estado.INVESTE)


func em_guarda() -> bool:
	return (partida.frade as Frade).em_guarda()


func bola_no_ar() -> bool:
	return partida.get_children().any(func(n: Node) -> bool: return n is BolaDoCajado and not n.is_queued_for_deletion())


## Quantos tiros da Varinha já saíram, e se vai algum no ar.
func tiros() -> int:
	return _tiros


func tiro_no_ar() -> bool:
	return partida.get_children().any(func(n: Node) -> bool: return n is TiroDaVarinha and not n.is_queued_for_deletion())


func estilhaco_no_ar() -> bool:
	return partida.get_children().any(func(n: Node) -> bool: return n is Estilhaco and not n.is_queued_for_deletion())


## Quantas pessoas a lasca que está no ar já pegou.
func estilhaco_pegou() -> int:
	for n in partida.get_children():
		if n is Estilhaco:
			return (n as Estilhaco).pegos.size()
	return 0


func dar_escudo(quanto: int) -> void:
	(partida.frade as Frade).ganhar_escudo(float(quanto), 40.0, 60.0)


## Põe-no em cima do corpo que há no chão, para o recolher ao passar.
func a_volta_do_corpo() -> void:
	for c in partida.corpos:
		if c.usavel():
			partida.frade.position = c.position + Vector3(0.6, 0, 0)
			return


func montar_roda(quantos: int, lacaios_de_pe: int) -> void:
	for i in int(quantos):
		var a := deg_to_rad(-60.0 + 120.0 * i / maxf(quantos - 1, 1))
		_boneco("ajudante" if i % 2 else "vizinha", partida.frade.position + Vector3(sin(a), 0, -cos(a)) * 1.5)
	if lacaios_de_pe > 0:
		dar_exercito(lacaios_de_pe)


## Gente parada em leque à frente dele, a `longe` metros, com vida para aguentar a foto. O último está sem arma e foge.
func montar_leque(quantos: int, longe: float, graus: float) -> void:
	for i in int(quantos):
		var a := deg_to_rad(-graus / 2.0 + graus * i / maxf(quantos - 1, 1))
		_boneco(["ajudante", "vizinha", "restolha"][i % 3], partida.frade.position + Vector3(sin(a), 0, -cos(a)) * (longe + 0.8 * (i % 2)))
		(partida.camponeses[-1] as Campones).vida_maxima = 900
		(partida.camponeses[-1] as Campones).vida = 900
	partida.frade.olhar_para(partida.frade.position + Vector3(0, 0, -3))


## Escreve os nós e põe estas habilidades na barra, por esta ordem.
func levar(quais: Array, nos_dela: Array) -> void:
	escrever_nos(quais + nos_dela)
	for i in quais.size():
		partida.heroi.levar(quais[i], i)
	(partida.frade as Frade).mana = partida.frade.mana_maxima
	(partida.frade as Frade).avisar_mana()


## Outra vez já: sem recarga e com a mana cheia.
func repor_tudo() -> void:
	for h: String in (partida.frade as Frade).recargas.keys():
		(partida.frade as Frade).recargas[h] = 0.0
		Eventos.recarga_mudou.emit(h, 0.0)
	(partida.frade as Frade).mana = partida.frade.mana_maxima
	(partida.frade as Frade).avisar_mana()


func alguem_lento() -> bool:
	return alguem_com("lentidao")


func alguem_arde() -> bool:
	return alguem_com("queimadura")


func alguem_gelado() -> bool:
	return alguem_com("congelamento")


func alguem_sangra() -> bool:
	return alguem_com("sangramento")


## O Apagar está à vista agora.
func apagou() -> bool:
	return efeitos.quantas("apaga") > 0


func acender_na_arma(n: int) -> void:
	(partida.frade as Frade).por_velas(int(n))


func velas_na_arma() -> int:
	return (partida.frade as Frade).velas_acesas


func velas_cravadas() -> int:
	return partida.meu.velas.size()


## O gelo de todos parte agora, como por um Estalar.
func partir_o_gelo() -> void:
	for c: Campones in partida.camponeses.duplicate():
		if c.congelado():
			var antes := c.antes_do_golpe()
			c.apanhar(30, partida.frade, "", "estalar")
			partida.depois_do_golpe(c, antes, partida.meu, partida.frade, "", "estalar", false)
			return


# --- eventos ---

## Começa este já, sem esperar a vez ("transbordo", "nevoeiro").
func comecar_evento(id: String) -> void:
	if partida.regente._comecar(id) and not partida.regente.agora.grande():
		partida.cores.saltar()


## Adianta o relógio do evento de agora: faltam `s` segundos para a fase mudar.
func faltam_ao_evento(s: float) -> void:
	partida.regente.agora.falta = s
	if partida.regente.agora is Transbordo:
		(partida.regente.agora as Transbordo)._avisou_o_fim = s < 10.0


## O rasto acaba daqui a `s` segundos.
func falta_ao_rasto(s: float) -> void:
	partida.regente.rasto["falta"] = s


func evento() -> String:
	var ev := partida.regente.agora
	return "%s %s" % [ev.id, (EventoDoMapa.Fase.keys()[ev.fase] as String).to_lower()] if ev else ""


func rasto() -> String:
	return partida.regente.rasto.get("cidade", "")


func nomes() -> int:
	return (partida.regente.agora as Transbordo).nomes if partida.regente.agora is Transbordo else 0


func dar_nomes(n: int) -> void:
	(partida.regente.agora as Transbordo)._ganhar(int(n), partida.frade.position)


func encher_o_espanto() -> void:
	(partida.regente.agora as Transbordo).espanto = int(partida.regente.agora.regra["espanto"]["cheio"])


func dar_fome(n: int) -> void:
	partida.heroi.fome = int(n)
	partida.regente.conheceu = true


## A dois passos da cova que os nomes já pagam (ou da batida).
func ir_ao_alvo_do_evento() -> void:
	var c := partida.regente.agora.alvo()
	por_em(c.x + 0.9, -c.z - 1.2)


func pecas_do_encaixe(encaixe: String) -> int:
	return partida.heroi.bolsa.filter(func(i: Dictionary) -> bool: return i["encaixe"] == encaixe).size()


func elites() -> int:
	return partida.lacaios.filter(func(l: Lacaio) -> bool: return l.elite).size()


func nomes_abaixo_de_60() -> bool:
	return nomes() < 60


func cacada() -> bool:
	return partida.regente.agora is Transbordo and (partida.regente.agora as Transbordo).cacada_em_cena()


## Quem luta com ele agora cai, pelo caminho das regras.
func limpar_a_luta() -> void:
	var todos: Array = partida.camponeses.duplicate()
	if partida.regente.agora:
		for b in partida.regente.agora.chamados:
			todos.append_array(b.vivos)
	for c: Campones in todos:
		if is_instance_valid(c) and c.vivo():
			c.apanhar(9999, partida.frade)


func aviso_no_chao() -> bool:
	return efeitos._avisos.any(func(a: AvisoNoChao) -> bool: return a.visible)


## Nada por perto, para fotografar a terra.
func sem_encontros() -> void:
	partida.encontros.clear()


func _boneco(tipo: String, onde: Vector3) -> Campones:
	var c := Campones.novo(partida, tipo, onde)
	partida.receber_campones(c)
	c.lutar()
	c.parado = true
	return c


## O quadro mais pesado que as regras permitem: praça de Pedralva, peças misturadas, 7 lacaios, 14 da vila e 15 corpos.
## A cena mais cara que o jogo faz: exército, chão cheio de corpos e `vivos` de pé, um pouco de cada tipo.
func montar_pior_quadro(lugar := "pedralva", vivos := 40) -> void:
	partida.em_paz = true
	partida.conquistas.clear()
	if partida._primeiro:
		partida._primeiro.dormir_de_novo()
		partida._primeiro = null
	partida.encontros.clear()
	if lugar != "":  # "" = onde ele já está
		ir_para_lugar(lugar)
	partida.heroi.nivel = 5
	for e: String in ["arma", "cabeca", "peito", "bracos", "pernas", "pes"]:
		partida.heroi.equipado[e] = Itens.feita(e, 30, "duas_penas" if e == "arma" else "aco_do_copista")
	partida.aplicar_heroi()
	dar_exercito(7)
	var o := partida.frade.position
	for i in int(Dados.tabela("regras")["limites"]["corpos_no_chao"]):
		_boneco("restolha", o + Vector3(-3.6 + 1.8 * (i % 5), 0, 1.6 + 1.1 * floorf(i / 5.0))).apanhar(999, partida.frade)
	var quem: Array[String] = ["garca", "vara", "fornada", "almotace", "cravo", "rezadeira", "miliciano", "corredeira", "ajudante", "vizinha", "restolha", "ajudante", "vizinha", "restolha"]
	for i in vivos:
		var tipo := quem[i] if i < quem.size() else ["ajudante", "vizinha", "restolha", "lobo", "cepo"][i % 5] as String
		_boneco(tipo, o + Vector3(-4.6 + 1.1 * (i % 9) + 0.5 * (i / 9 % 2), 0, -2.4 - 1.25 * floorf(i / 9.0))).olhar_para(o)


## Quantos lutam à volta dele, para a câmera abrir o quadro.
func _contar_a_volta(delta: float) -> void:
	_conta_em -= delta
	if _conta_em > 0.0:
		return
	_conta_em = 0.25
	var ate := float(Dados.tabela("regras")["camera"]["horda"]["conta_a_m"])
	camera.contar_a_volta(partida.camponeses.filter(func(c: Campones) -> bool: return c.na_luta() and c.distancia(partida.frade) <= ate).size())


## "o Cepo" é um só: "O Cepo". Gente repetida tem só o ofício: "Um forcado", "Uma arqueira".
## Quem caiu sem ninguém lhe ter batido lia só " derrubou você".
static func _quem_derrubou(nome: String) -> String:
	return "Você caiu" if nome == "" else "%s derrubou você" % _quem_foi(nome)


static func _quem_foi(nome: String) -> String:
	if nome.begins_with("o ") or nome.begins_with("a "):
		return nome.left(1).to_upper() + nome.substr(1)
	for p: Dictionary in (Dados.tabela("elites")["poderes"] as Dictionary).values():
		if nome.contains(" " + String(p["de"])):  # "Lenhador das Brasas" já é um nome
			return nome
	return ("Uma " if nome.ends_with("a") else "Um ") + nome.to_lower()


func gesto_do_novo() -> String:
	return Provas.new(self, partida).gesto_do_novo()


func ponto_do_golpe() -> String:
	return Provas.new(self, partida).ponto_do_golpe()


func habito() -> String:
	return partida.mundo.habito


## Quem saiu de costas ao alcance de poucos passos (8 m) está dentro da tela, com folga da beirada?
func de_costas_na_tela() -> bool:
	var tela := get_viewport().get_visible_rect().size
	var perto := partida.camponeses.filter(func(c: Campones) -> bool: return c.de_costas() and c.distancia(partida.frade) < 8.0)
	return not perto.is_empty() and perto.all(func(c: Campones) -> bool:
		return Rect2(tela * 0.06, tela * 0.88).has_point(camera.unproject_position(c.position + Vector3(0, 0.9, 0))))


## Põe uma defesa de cidade em cena (métodos de `Provas`): prova("corrida"), prova("trecho", 0, -8).
func prova(qual: String, a: Variant = null, b: Variant = null, c: Variant = null, d: Variant = null) -> void:
	Provas.new(self, partida).callv(qual, [a, b, c, d].filter(func(v: Variant) -> bool: return v != null))


func builds_guardadas() -> int:
	return partida.heroi.builds.size()


## O robô não tem teclado: escreve na caixa que está aberta.
func escrever_na_janela(texto: String) -> void:
	var c := get_viewport().gui_get_focus_owner() as LineEdit
	if c == null:
		c = hud.arvore.find_child("Nome da build", true, false) as LineEdit
	c.text = texto


## Tira do jogo uma peça que a build `i` usa e ele não veste nas outras: é como se a tivesse vendido.
func perder_a_peca_da_build(i: int) -> void:
	var h := partida.heroi
	var e: String = (h.builds[i]["pecas"] as Dictionary).keys()[0]
	h.equipado[e] = Itens.feita(e, 5, h.equipado[e]["familia"])
	h.mudou.emit()


func abrir_tormentos() -> void:
	_abrir_tormentos()


func na_masmorra() -> bool:
	return partida.atividades.masmorra.andando()


func masmorra_fase() -> String:
	return (Masmorra.Fase.keys()[partida.atividades.masmorra.fase] as String).to_lower()


## A sala em que está, ou a que vem a seguir (a primeira é 1).
func masmorra_sala() -> int:
	return partida.atividades.masmorra.sala + 1


func masmorra_vitorias() -> int:
	return partida.atividades.masmorra.vitorias()


func firmando() -> bool:
	return hud.firmar.visible


func pedra_a_cair() -> bool:
	return not partida.atividades.masmorra.pedra().is_empty()


func pipa_avisa() -> bool:
	var s := partida.atividades.masmorra.agora
	return s != null and s.pipas != null and not s.pipas.solta.is_empty()


func pipa_rola() -> bool:
	return pipa_avisa() and partida.atividades.masmorra.agora.pipas.rolando()


## Há uma fila de fardos em aviso, ou a arder?
func fardo_avisa() -> bool:
	return _algum_fardo(FardosDaMasmorra.Troco.AVISA)


func fardo_arde() -> bool:
	return _algum_fardo(FardosDaMasmorra.Troco.ARDE)


## Na sala do fogo atrás: há uma faixa do chão em aviso, ou a arder?
func faixa_avisa() -> bool:
	return _alguma_faixa(FardosDaMasmorra.Troco.AVISA)


func faixa_arde() -> bool:
	return _alguma_faixa(FardosDaMasmorra.Troco.ARDE)


func _alguma_faixa(como: int) -> bool:
	var s := partida.atividades.masmorra.agora
	return s != null and s.fardos != null and s.fardos.faixas.any(func(f: Dictionary) -> bool: return f["como"] == como)


## O carro das brasas já chegou ao fim?
func carro_chegou() -> bool:
	var s := partida.atividades.masmorra.agora as SalaDoCarro
	return s != null and s.chegou()



## O baú à espera ainda tem as peças que `prova lembra_as_pecas` viu?
func mesmas_pecas() -> bool:
	return Provas.sao_as_mesmas(partida.despojos.pendente.get("itens", []))


func caseira_chama() -> bool:
	var s := partida.atividades.masmorra.agora as SalaDaCaseira
	return s != null and s.como == SalaDaCaseira.Chama.CHAMA


func caseira_aberta() -> bool:
	var s := partida.atividades.masmorra.agora as SalaDaCaseira
	return s != null and s.chefe() != null and s.chefe().exposto()


func _algum_fardo(como: int) -> bool:
	var s := partida.atividades.masmorra.agora
	return s != null and s.fardos != null and s.fardos.trocos.any(func(q: Dictionary) -> bool: return q["como"] == como)


## Quantas filas desta sala já se passam.
func filas_abertas() -> int:
	var s := partida.atividades.masmorra.agora
	return s.tapa.filas.filter(func(f: Dictionary) -> bool: return f["aberta"]).size() if s and s.tapa else 0


## A água de alguma roda está em aviso? E a mudar de tanque?
func agua_avisa() -> bool:
	return _alguma_agua(AguaDaMasmorra.Roda.AVISA)


func agua_muda() -> bool:
	return _alguma_agua(AguaDaMasmorra.Roda.MUDA)


func _alguma_agua(como: int) -> bool:
	var s := partida.atividades.masmorra.agora
	return s != null and s.agua != null and s.agua.pares.any(func(p: Dictionary) -> bool: return p["como"] == como)


## Em que tanque desta sala está a água que vai e vem (a contar de 0). -1 = aqui não há.
func agua_no_tanque() -> int:
	var s := partida.atividades.masmorra.agora
	return s.agua.pares[0]["leva"][roundi(s.agua.pares[0]["foi"])] if s and s.agua else -1


## Quantas vezes se girou uma roda nesta sala, e quantas a água mudou sozinha.
func rodas_giradas() -> int:
	var s := partida.atividades.masmorra.agora
	return s.agua.giradas if s and s.agua else 0


func mares() -> int:
	var s := partida.atividades.masmorra.agora
	return s.agua.sozinhas if s and s.agua else 0


## Braseiros já apagados, na sala deles.
func almotace_atolou() -> bool:
	var s := partida.atividades.masmorra.agora as SalaDaCisterna
	return s != null and s.chefe() != null and s.chefe().exposto()


func almotace_ergue_o_braco() -> bool:
	var s := partida.atividades.masmorra.agora as SalaDaCisterna
	return s != null and s._braco > 0.5


func almotace_mandou() -> int:
	var s := partida.atividades.masmorra.agora as SalaDaCisterna
	return s.mandadas if s else 0


func braseiros_apagados() -> int:
	var s := partida.atividades.masmorra.agora as SalaDosBraseiros
	return s.apagados() if s else 0


## Os pés dele estão na água?
func na_agua() -> bool:
	var s := partida.atividades.masmorra.agora
	return s != null and s.agua != null and s.agua.molha(partida.frade.position)


func masmorra_quedas() -> int:
	return partida.atividades.masmorra.quedas


func ondas_fase() -> String:
	return (Ondas.Fase.keys()[partida.atividades.ondas.fase] as String).to_lower()


func degrau_aberto() -> int:
	return partida.atividades.ondas.degrau_aberto()


func degrau_agora() -> int:
	return partida.atividades.ondas.degrau


func onda_agora() -> int:
	return partida.atividades.ondas.onda


func almas() -> int:
	return partida.atividades.ondas.almas


func ofertas_em_vigor() -> int:
	return partida.atividades.ondas.ofertas.size()


func noticia_na_tela() -> bool:
	return hud.conselho().begins_with("Correu a notícia")


## Em que ponto está o lugar do campo em que ele está: "livre", "andando", "fechada", "feita" ou "".
func lugar_aqui() -> String:
	var a := partida.atividades.aqui()
	return ["livre", "andando", "fechada", "feita"][a.estado] if a else ""


func lugares_feitos() -> int:
	return partida.usados.size()


## As covas já mostraram a ordem e esperam os pés dele?
func covas_esperam() -> bool:
	return (partida.atividades.de("covas_dos_rocadores") as AtividadeCovas).passo_de == AtividadeCovas.Passo.PISA


func cova_brilha() -> bool:
	return (partida.atividades.de("covas_dos_rocadores") as AtividadeCovas).brilha >= 0


func anta_aberta() -> bool:
	return (partida.atividades.de("anta_da_moura") as AtividadeAnta).aberta


func pedra_vem() -> bool:
	return not (partida.atividades.de("pedreira_da_ponte") as AtividadePedreira).pedra.is_empty()


func mo_gira() -> bool:
	return (partida.atividades.de("moinho_do_passadico") as AtividadeMoinho).girando()


func mo_na_marca() -> bool:
	var m := partida.atividades.de("moinho_do_passadico") as AtividadeMoinho
	return m.girando() and (m.volta > 0.93 or m.volta < 0.02) and not partida.frade.preso()


func escudo_alto() -> bool:
	return (partida.frade as Frade).escudo >= 10.0


func ela_corre() -> bool:
	return Provas.new(self, partida).estado()["corre"]


func ela_bate() -> bool:
	return Provas.new(self, partida).estado()["bate"]


func ferro_tocou() -> bool:
	return Provas.new(self, partida).estado()["tocou"]


func linha_por() -> String:
	return Provas.new(self, partida).linha().abriu_por


func linha_de_pe() -> bool:
	var l := Provas.new(self, partida).linha()
	return l.de_pe() == 5 and l.guardas.values().all(func(c: Campones) -> bool: return c.na_vaga())


func chao_aceso() -> bool:
	return efeitos.faixa_visivel()


## O chefe está no meio de um golpe avisado no chão.
func chefe_golpeia() -> bool:
	return partida.camponeses.any(func(c: Campones) -> bool: return c.ficha.get("chefe", false) and c.ator.acao == "attack")


func laminas_presas() -> int:
	return partida.camponeses.filter(func(c: Campones) -> bool: return c.descoberto()).size()


func linha_recuou() -> bool:
	return Provas.new(self, partida).linha().fase == Linha.Fase.DESFEITA


func portas_batendo() -> bool:
	return Provas.new(self, partida).feira().trechos.any(func(e: Dictionary) -> bool: return e["passo"] == DefesaDaFeira.Passo.AVISO)


func pediu_para_sair() -> bool:
	return saiu


func carros_caidos() -> int:
	return Provas.new(self, partida).feira().carros.size()


func de_costas() -> int:
	return partida.camponeses.filter(func(c: Campones) -> bool: return c.de_costas()).size()


## Fecha e abre o jogo, como quem sai do app: salva pelo mesmo caminho e recomeça a cena do disco.
func fechar_e_abrir() -> void:
	notification(NOTIFICATION_APPLICATION_PAUSED)
	get_tree().paused = false
	get_tree().reload_current_scene.call_deferred()


## Apaga o salvo, para o roteiro começar como na primeira vez.
func zerar_progresso() -> void:
	Guardar.apagar()
	_de_quem = Guardar.atual()
	_por_estrear = true
	_nova_jornada({})
	_abertura(false)


# --- poderes lendários e Ultimate ---

## Uma Lendária com este poder, na bolsa.
func dar_poder(id: String, encaixe: String, sorte: float) -> void:
	partida.heroi.guardar(Poderes.por(Itens.sortear(partida.sorte, 20, "raro", encaixe).merged({"raridade": "lendario"}, true), id, sorte))


## Veste a peça que entrou por último na bolsa.
func vestir_a_ultima() -> void:
	partida.heroi.vestir(partida.heroi.bolsa.size() - 1)


func por_no_livro(quais: Array) -> void:
	for id: String in quais:
		partida.heroi.aprender(id, 0.6)


func poderes_no_livro() -> int:
	return partida.heroi.livro.size()


func poderes_vestidos() -> int:
	return partida.heroi.poderes_vestidos().size()


## A espera do prêmio de uma cidade tomada antes de haver Lendárias.
func dever_lendaria(cidade: String) -> void:
	partida.heroi.a_escolher.append(cidade)


## Quantas velas do Ofício ardem agora.
func velas() -> int:
	return partida.meu.trevas.acesas


## Quantos pisões a Besta dele já deu; -1 sem Besta.
func pisadas() -> int:
	return partida.meu.besta.pisadas if partida.meu.besta else -1


## Quantas vezes a Besta dele já rugiu; -1 sem Besta.
func rugidos() -> int:
	return partida.meu.besta.rugidos if partida.meu.besta else -1


func suprema_dele() -> String:
	return partida.heroi.ultimate()


func ultimate_falta() -> int:
	return ceili((partida.frade as Frade).falta_a_ultimate())


func por_a_recarga(segundos: float) -> void:
	(partida.frade as Frade).repor_a_ultimate(segundos)


## O nome da peça que ele acabou de apanhar usa a mesma linha, mas não é conselho: é a sorte que manda nele.
func conselho_na_tela() -> String:
	return "" if hud.conselho() == _peca_dita else hud.conselho()


func trevas_a_vista() -> bool:
	return efeitos._elementos.trevas.mostra()


func poderes_na_bolsa() -> int:
	return partida.heroi.bolsa.filter(func(i: Dictionary) -> bool: return Poderes.da_peca(i) != "").size()
