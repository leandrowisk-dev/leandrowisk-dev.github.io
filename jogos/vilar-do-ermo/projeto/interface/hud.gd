class_name Hud
extends CanvasLayer
## Tela do jogo: vida, mana, nível, lacaios, botões, mapa, bolsa, avisos e painéis. Só escuta `Eventos` e devolve escolhas.

signal pediu(o_que: String)

## A tela do desenho tem 1280x720. O que é do polegar prende-se à borda de baixo e do lado dele; o que é de ler, à de cima.
const DESENHO := Vector2(1280, 720)
## [x, y, lado] de cada botão da luta no desenho; as habilidades vão por espaço da barra.
## Uma volta de raio 160 em torno de Atacar: entre dois toques vizinhos há sempre 12.
const LUGAR := {"atacar": [1152.0, 610.0, 136.0], "esquivar": [1004.7, 672.5, 84.0], "beber": [900.0, 672.5, 84.0], "corpo": [900.0, 568.0, 84.0]}
const DAS_HABILIDADES := [[995.9, 575.1], [1045.4, 490.7], [1134.7, 450.9], [1230.5, 470.6]]
const HABILIDADE := 84.0
## Um tablet grande tem esta altura, em pontos: até aqui os botões são do tamanho do dedo.
const TOQUE_ATE := 1000.0
const DA_ULTIMATE := [1200.0, 368.0, 98.0]
## Numa tela mais baixa do que isto a câmera sobe um pouco, para quem vem de baixo não entrar atrás dos globos.
const BAIXA := 640.0
## Quanto um texto pode esperar a vez, e quanto leva a surgir ou sumir.
const ESPERA_S := 14.0
const PERIGO_ESPERA_S := 2.0
const EVENTO_ESPERA_S := 5.0
## Só com este tempo sem luta entra um conselho.
const CALMA_S := 1.0
const LUGAR_ESPERA_S := 8.0
const SOME_S := 0.25
var painel := Painel.new()
var inicio := TelaDeInicio.new()
var ficha := FichaDoHeroi.new()
var arvore := TelaDaArvore.new()
var missoes := TelaDasMissoes.new()
var escolha := Escolha.new()
var firmar := TelaDoFirmar.new()
var ondas := TelaDasOndas.new()
## As telas do pátio, pelo nome de quem está lá.
var patio: Dictionary = {"aldara": TelaDaAldara.new(), "rui": TelaDoRui.new(), "bau": TelaDoBau.new()}
var opcoes := TelaDeOpcoes.new()
## 1 = botões da luta à direita; -1 = à esquerda, com o polegar de andar do outro lado.
var lado := 1.0
## Quanto crescem os botões da luta.
var tamanho := 1.0
var _polegar := Direcional.new()
var heroi: Heroi
var mosteiro: Mosteiro
## Quem está em jogo: sabe o que cada habilidade lhe custa, com os descontos.
var _dele: Frade
var _jogo := Control.new()
var _medidor := Esferas.new()
var _baculo := Baculo.new()
var _minimapa := Minimapa.new()
var _do_livro := BotaoDoLivro.new()
var _escondidos := GolpeEscondido.new()
## O livro: as abas por cima da página aberta.
var livro := Livro.new()
var _botoes: Dictionary = {}
## Um botão por habilidade que existe; à mostra, só as da barra dele.
var _habilidades := Classe.do_jogo(Classe.atual())
## A dela tem lugar próprio, no arco de fora, e só aparece depois de escrita.
var _supremas := Classe.supremas(Classe.atual())
var _uso: BotaoToque
var _ferida := ColorRect.new()
var _dor := 0.0
var _anuncio := Estilo.nome("", 46)
var _conselho := Estilo.rotulo("", 31)
## O que se lê por cima da terra tem contorno grosso: na névoa clara o laranja sumia.
const CONTORNO := 11
var _onde := Estilo.nome("", 27)
var _objetivo := Estilo.rotulo("", 23)
var _area_da_tarefa := Rect2()
## Quadros por segundo, para quem os pediu nas Opções.
var _quadros := Estilo.rotulo("", 22, Estilo.TEXTO_FRACO)
var _numeros := Numeros.new()
var _chefe := BarraDoChefe.new()
## Aponta quem corre quando ela sai da vista. A cena diz quem é o frade.
var de_fora := AlvoDeFora.new()
var da_flecha := PontaDaFlecha.new()
var do_evento := PontaDoEvento.new()
var _medidor_do_evento := MedidorDoEvento.new()
var _medidor_das_ondas := MedidorDasOndas.new()
## A frase grande das Ondas: cala as outras enquanto se lê.
var _faixa := FaixaDaOnda.new()
## Lugar do campo por fazer, fora da vista.
var convite := ConviteDoLugar.new()
var nomes_do_chao := NomesDoChao.new()
var rotulos_da_sala := RotulosDaSala.new()
## Decide que texto grande está na tela: nunca dois.
var voz := Voz.new()
## O pedido que cada rótulo mostra, e se o ensaio os deixa acesos.
var _mostra: Dictionary = {}
var _ensaio := false
var _preto := ColorRect.new()
var _anda_preto: Tween


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(Caras.new())
	_montar_ferida()
	_jogo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jogo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_jogo)
	_jogo.add_child(_numeros)  # por baixo dos botões
	_numeros.tapado = _onde_se_le
	_numeros.no_alto = _barra_do_alto
	_numeros.da_tarefa = _onde_esta_a_tarefa
	_jogo.add_child(_chefe)
	_jogo.add_child(_medidor_do_evento)
	_jogo.add_child(_medidor_das_ondas)
	_jogo.add_child(_faixa)
	_jogo.add_child(de_fora)
	_jogo.add_child(da_flecha)
	_jogo.add_child(do_evento)
	_jogo.add_child(rotulos_da_sala)
	rotulos_da_sala.calados = func() -> bool: return _anuncio.modulate.a > 0.0 and _anuncio.visible or voz.quer(Voz.Ordem.LUGAR)
	rotulos_da_sala.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jogo.add_child(nomes_do_chao)
	nomes_do_chao.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jogo.add_child(convite)
	_polegar.process_mode = Node.PROCESS_MODE_PAUSABLE
	_jogo.add_child(_polegar)
	_jogo.add_child(_baculo)
	_jogo.add_child(_medidor)
	for nome: String in ["atacar", "esquivar", "beber", "corpo"] + _habilidades:
		_botoes[nome] = BotaoAcao.criar(nome, _lado_de(nome))
		_jogo.add_child(_botoes[nome])
	for u in _supremas:
		(_botoes[u] as Control).hide()
	(_botoes["corpo"] as Control).visible = Frade.corpo_no_botao()
	_jogo.add_child(_minimapa)
	_minimapa.tocado.connect(func() -> void: pediu.emit("mapa"))
	_jogo.add_child(_do_livro)
	_do_livro.tocado.connect(func() -> void: pediu.emit("bolsa"))
	_uso = BotaoToque.new("Usar")
	_uso.name = "Uso"
	_uso.clip_text = true  # a largura é a do lugar; `caber` encolhe a letra
	_uso.resized.connect(Estilo.caber.bind(_uso))
	Estilo.por_letra(_uso, 31)
	_uso.draw.connect(_vestir_o_uso)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		_uso.add_theme_stylebox_override(e, _DO_USO)
	_jogo.add_child(_uso)
	_jogo.add_child(_escondidos)
	_uso.tocado.connect(func() -> void: Eventos.botao_apertado.emit("usar"))
	_uso.hide()
	for l: Label in [_anuncio, _conselho]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.modulate.a = 0.0
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_quadros.name = "Quadros"
	_quadros.hide()
	for l: Label in [_onde, _objetivo, _anuncio, _conselho, _quadros]:
		l.add_theme_constant_override("outline_size", CONTORNO)
		_jogo.add_child(l)
	process_priority = 10  # depois das pontas: é aqui que se decide quais ficam
	_preto.color = Color(0.02, 0.02, 0.03)
	_preto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_preto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_preto.modulate.a = 0.0
	_preto.hide()
	add_child(_preto)
	add_child(ficha)
	add_child(arvore)
	add_child(missoes)
	add_child(ondas)
	add_child(escolha)
	add_child(firmar)
	for quem: String in patio:
		add_child(patio[quem])
	add_child(painel)
	add_child(inicio)
	add_child(opcoes)
	livro.pediu.connect(func(aba: String) -> void: pediu.emit(aba))
	add_child(livro)
	painel.escolheu.connect(func(botao: String) -> void: pediu.emit(botao))
	_escutar()
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


## A laje do botão de usar vem da folha da luta, com um fio de luz por baixo do nome.
static var _DO_USO := CaixaRelicario.nova("laje", Vector2(64, 60), 8.0, 0.0, "", "luta")


func _vestir_o_uso() -> void:
	Folhas.liso(_uso, "luta", Rect2(20, _uso.size.y - 13.0, _uso.size.x - 40.0, 4.0), Estilo.DESTAQUE)


func _escutar() -> void:
	Eventos.opcoes_mudaram.connect(func(erguer: bool, colher: bool) -> void: (_botoes["corpo"] as BotaoAcao).usos(erguer, colher))
	Eventos.habilidade_pode.connect(func(nome: String, sim: bool) -> void: (_botoes[nome] as BotaoAcao).acender(sim))
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void:
		_uso.hide()
		for nome: String in _botoes:
			if nome not in ["atacar", "esquivar", "beber"]:
				(_botoes[nome] as BotaoAcao).acender(false))
	Eventos.venancio_ferido.connect(func(_quanto: int) -> void: _dor = 1.0)
	Eventos.heroi_mudou.connect(_atualizar_heroi)
	Eventos.xp_ganha.connect(func(_q: int, _o: Vector3) -> void: _atualizar_a_experiencia())
	Eventos.uso_mudou.connect(func(texto: String) -> void:
		_uso.visible = texto != ""
		_uso.text = texto
		Estilo.caber(_uso))
	Eventos.aviso.connect(func(texto: String, segundos: float) -> void: voz.pedir(Voz.Ordem.CONSELHO, texto, Estilo.TEXTO, segundos, ESPERA_S))
	Eventos.perigo.connect(func(texto: String, segundos: float) -> void: voz.pedir(Voz.Ordem.PERIGO, texto, Estilo.CALOR.lightened(0.45), segundos, PERIGO_ESPERA_S))
	Eventos.escureceu.connect(_escurecer)


func _atualizar_a_experiencia() -> void:
	if heroi:
		_medidor.xp = 1.0 if heroi.no_topo() else float(heroi.xp) / heroi.xp_para_subir()


func _atualizar_heroi() -> void:
	if heroi == null:
		return
	_atualizar_a_experiencia()
	for h in _habilidades:
		(_botoes[h] as BotaoAcao).trancar(0 if heroi.aberta(h) else int(heroi.habilidades()[h]["nivel"]))
		(_botoes[h] as BotaoAcao).custo = ceili(float((_dele.regra_de(h) if is_instance_valid(_dele) else heroi.habilidades()[h])["mana"]))
	(_botoes["atacar"] as BotaoAcao).cara = Caras.do_golpe("atacar", heroi)
	_por_a_barra()
	_do_livro.por_ver = heroi.novas + heroi.pontos
	if livro.visible:
		livro.atualizar(heroi)


## Cada espaço da barra no seu lugar, com o botão da habilidade que ele leva. O que o nível ainda não abriu não aparece.
func _por_a_barra() -> void:
	var barra: Array = heroi.espacos.slice(0, Arvore.espacos(heroi.nivel)) if heroi else Classe.a_mostra(Classe.atual())
	for h in _habilidades:
		if h in _supremas:
			_no_lugar(h, DA_ULTIMATE[0], DA_ULTIMATE[1])
			if not _em_pe():  # botões maiores numa tela baixa: não encosta no minimapa
				(_botoes[h] as Control).position.y = maxf((_botoes[h] as Control).position.y, area().position.y + 142.0)
			(_botoes[h] as Control).visible = heroi != null and heroi.ultimate() == h
			continue
		var i := barra.find(h)
		(_botoes[h] as Control).visible = i >= 0 and (heroi == null or heroi.aberta(h))
		if i >= 0:
			_no_lugar(h, DAS_HABILIDADES[i][0], DAS_HABILIDADES[i][1])
	_ligar_o_ferro(barra)


## A haste e a volta seguem os botões que estão à mostra.
func _ligar_o_ferro(barra: Array) -> void:
	var meio := func(nome: String) -> Vector2: return (_botoes[nome] as Control).position + (_botoes[nome] as Control).size / 2.0
	_baculo.lado = lado
	_baculo.vida = _medidor.position + _medidor.da_vida()
	_baculo.mana = _medidor.position + _medidor.da_mana()
	_baculo.haste.assign([meio.call("beber"), meio.call("esquivar"), meio.call("atacar")])
	_baculo.volta.assign([meio.call("esquivar")])
	for h: String in barra + _supremas:
		if _botoes.has(h) and (_botoes[h] as Control).visible:
			_baculo.volta.append(meio.call(h))
	_baculo.queue_redraw()


## Mostra ou esconde o que só serve jogando.
func jogando(sim: bool) -> void:
	_jogo.visible = sim
	_arrumar()
	if sim:
		Folhas.para_jogar()


## `espera` = depois disso já não vale a pena dizer.
func anunciar(texto: String, cor := Estilo.TEXTO, segundos := 1.9, espera := LUGAR_ESPERA_S) -> void:
	voz.pedir(Voz.Ordem.LUGAR, texto, cor, segundos + 2.0 * SOME_S, espera)


func dizer_do_evento(texto: String, segundos: float, cor := Estilo.DESTAQUE.lightened(0.3)) -> void:
	voz.pedir(Voz.Ordem.EVENTO, texto, cor, segundos, EVENTO_ESPERA_S)


## Telas que a primeira abertura montaria no meio do jogo: a de carregamento mostra uma de cada, por baixo do pano.
func telas() -> Array[String]:
	return ["letras", "evento", "ondas", "entrada", "tormentos", "ofertas", "baus", "ferida", "bolsa", "atributos", "arvore", "missoes", "premio", "encaixe", "para_onde", "firmar", "santuario", "aldara", "rui", "gravar", "bau", "pausa", "inicio", "opcoes"]


func ensaiar(tela: String) -> void:
	match tela:
		"letras":
			jogando(true)
			_ensaio = true
			var letras := {}
			for frase in Conselhos.frases():
				for i in frase.length():
					letras[frase[i]] = true
			for l: Label in [_anuncio, _conselho, _onde, _objetivo]:
				l.text = "".join(letras.keys()) + "0123456789"
				l.modulate.a = 1.0
			_uso.show()
			convite.ensaio = true
			_numeros.ensaiar()
		"evento":
			jogando(true)
			do_evento.ensaio = true
			_medidor_do_evento.ensaio = true
		"ondas":
			jogando(true)
			_medidor_das_ondas.ensaio = true
			_faixa.ensaio = true
			_medidor_das_ondas.passo(0.0)
			_faixa.passo(0.0)
		"entrada", "tormentos", "ofertas", "baus":
			_ensaiar_as_ondas(tela)
		"ferida":
			_dor = 1.0
		"bolsa":
			ficha.abrir(heroi)
			livro.abrir("heroi", heroi)
		"atributos":
			ficha.abrir(heroi)
			ficha.mostrar_aba("Herói")
		"missoes":
			missoes.abrir(_chefe.jornada)
		"arvore":
			arvore.abrir(heroi, true, "Mortos")
			arvore.tocar_no("avancar")
		"premio":
			var peca := Itens.feita("peito", 10, "couro_do_coveiro")
			var com_poder := Poderes.por(Itens.feita("peito", 10, "couro_do_coveiro", "lendario"), Poderes.itens().keys()[0], 0.5)
			escolha.abrir_pecas("", [peca, com_poder, com_poder], heroi)
		"encaixe":
			escolha.abrir_encaixe(heroi, "raro")
		"para_onde":
			escolha.abrir_para_onde(heroi)
		"firmar":
			firmar.abrir(heroi, 10)
		"santuario":
			escolha.abrir_santuario(["mare", "lendaria"])
		"gravar":
			(patio["rui"] as TelaDoRui).abrir(heroi, mosteiro, "")
			(patio["rui"] as TelaDoRui).mostrar_aba(TelaDoRui.GRAVAR)
		"aldara", "rui", "bau":
			(patio[tela] as TelaDoPatio).abrir(heroi, mosteiro, "")
		"pausa":
			painel.abrir("Pausa", Estilo.TEXTO, ["Continuar", "Tela de início"] as Array[String], ["Continuar", "Tela de início"] as Array[String], ["Opções"] as Array[String], Dificuldade.padrao())
		"inicio":
			inicio.abrir()
		"opcoes":
			opcoes.abrir()


## As três telas das Ondas com o que houver para mostrar, sem partida nenhuma.
func _ensaiar_as_ondas(tela: String) -> void:
	var o := _chefe.jornada.atividades.ondas
	if tela == "entrada":
		ondas.abrir_entrada(o, heroi, "")
		return
	if tela == "tormentos":
		ondas.abrir_tormentos(o, heroi, Dificuldade.padrao())
		return
	var antes := o.na_mesa
	if tela == "ofertas":
		o.na_mesa = o.sortear_ofertas(RandomNumberGenerator.new())
		ondas.abrir_ofertas(o, heroi)
		await get_tree().process_frame
		o.na_mesa = antes
		return
	ondas.abrir_baus(o, heroi)


## Fim do ensaio de uma tela.
func descansar() -> void:
	jogando(false)
	_ensaio = false
	_mostra.clear()
	voz.calar()
	_dor = 0.0
	do_evento.ensaio = false
	_medidor_do_evento.ensaio = false
	_medidor_das_ondas.ensaio = false
	_faixa.ensaio = false
	ondas.hide()
	convite.ensaio = false
	_uso.hide()
	for l: Label in [_anuncio, _conselho, _onde, _objetivo]:
		l.text = ""
	for l: Label in [_anuncio, _conselho]:
		l.modulate.a = 0.0
	_numeros.descansar()
	ficha.hide()
	arvore.hide()
	missoes.hide()
	escolha.hide()
	firmar.hide()
	for t: TelaDoPatio in patio.values():
		t.hide()
	painel.fechar()
	inicio.hide()
	opcoes.hide()
	livro.hide()


## Um texto novo só entra depois de o anterior sair: dois rótulos nunca se veem juntos.
func _falar(delta: float) -> void:
	var vez := voz.passo(delta, _sossego()) if not _faixa.visible else {}
	var rotulo: Label = null
	if not vez.is_empty():
		rotulo = _anuncio if vez["ordem"] == Voz.Ordem.LUGAR else _conselho
		if rotulo == _anuncio:
			_anuncio.add_theme_font_size_override("font_size", Estilo.que_caiba(vez["texto"], 46, _anuncio.get_meta("cabe", 700.0), Estilo.titulo()))
	var livre := true
	for l: Label in [_anuncio, _conselho]:
		var fica := l == rotulo and is_same(_mostra.get(l, {}), vez)
		if not fica:
			l.modulate.a = move_toward(l.modulate.a, 0.0, delta / SOME_S)
		livre = livre and (fica or l.modulate.a <= 0.0)
	if rotulo == null or not livre:
		return
	if not is_same(_mostra.get(rotulo, {}), vez):
		_mostra[rotulo] = vez
		rotulo.text = vez["texto"]
		rotulo.add_theme_color_override("font_color", vez["cor"])
	rotulo.modulate.a = move_toward(rotulo.modulate.a, 1.0, delta / SOME_S)
	voz.leu(delta)


## Sem luta nem barra no alto da tela: é quando se lê um conselho.
func _sossego() -> bool:
	return not _chefe.visible and (not is_instance_valid(_chefe.jornada) or _chefe.jornada.sem_luta >= CALMA_S)


## Pode vir um conselho agora, sem fazer fila?
func calado() -> bool:
	return voz.calada() and _sossego()


## O lugar da frase que está na tela, ou um retângulo vazio.
func _onde_se_le() -> Rect2:
	if _faixa.visible:
		return Rect2(_faixa.global_position, Vector2(_faixa.size.x, 116))
	for l: Label in [_conselho, _anuncio]:
		if l.modulate.a > 0.05 and l.is_visible_in_tree() and l.text != "":
			return l.get_global_rect()
	return Rect2()


## O que o alto da tela ocupa durante as Ondas: ali não se escreve número nem nome de gente.
func _barra_do_alto() -> Rect2:
	return _medidor_das_ondas.get_global_rect() if _medidor_das_ondas.visible else Rect2()


func _onde_esta_a_tarefa() -> Rect2:
	return _area_da_tarefa if _objetivo.is_visible_in_tree() else Rect2()


## O aviso que está na tela agora.
func conselho() -> String:
	return _conselho.text if _conselho.modulate.a > 0.5 else ""


func dizer_onde(texto: String) -> void:
	if _onde.text != texto:
		_onde.text = texto
		_por_o_objetivo()


## O lugar e a tarefa ficam entre a barra do alto e o livro: com chefe ou evento a coluna estreita e a tarefa parte em linhas.
func _por_o_objetivo() -> void:
	var cheio := _no_alto()
	var livre: float = _do_livro.position.x - 16.0 - (_chefe.position.x + _chefe.size.x + 8.0 if cheio and not _em_pe() else 24.0)
	var larg := clampf(livre, 150.0, 420.0)
	_onde.add_theme_font_size_override("font_size", Estilo.que_caiba(_onde.text, 30, larg, Estilo.titulo()))
	for l: Label in [_onde, _objetivo]:
		if l.size.x != larg:
			l.size.x = larg
			l.position.x = _do_livro.position.x - 16.0 - larg
	_objetivo.position.y = _onde.position.y + 34.0 * Estilo.letra
	# só onde há letra: a coluna é mais larga do que o texto, e ao lado dele ainda cabe um nome
	var de_lado := 0.0
	for l: Label in [_onde, _objetivo]:
		if l.text != "":
			de_lado = maxf(de_lado, l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x)
	de_lado = minf(de_lado, larg)
	_area_da_tarefa = Rect2(_onde.position + Vector2(larg - de_lado, 0), Vector2(de_lado, _objetivo.position.y + maxi(_objetivo.get_line_count(), 1) * _objetivo.get_line_height() - _onde.position.y)).grow(6.0) if de_lado > 0.0 else Rect2()


func dizer_objetivo(texto: String) -> void:
	if _objetivo.text != texto:
		_objetivo.text = texto
		_por_o_objetivo()


## Quem está em jogo agora: as pontas e a barra perguntam a ele.
func seguir(jornada: Jornada) -> void:
	mosteiro = jornada.mosteiro
	convite.jornada = jornada
	do_evento.jornada = jornada
	_medidor_do_evento.jornada = jornada
	_medidor_das_ondas.jornada = jornada
	_chefe.jornada = jornada
	_minimapa.seguir(jornada)
	_escondidos.frade = jornada.frade
	voz.calar()
	_dele = jornada.frade as Frade
	(_botoes[_dele.ultimate()] as BotaoAcao).repor(_dele.falta_a_ultimate(), float(_dele.da_ultimate()["recarga_s"]))


## Fecha a tela em `segundos` depois de `daqui_a`, e abre de novo.
func _escurecer(segundos: float, daqui_a: float) -> void:
	if _anda_preto:
		_anda_preto.kill()
	_preto.show()
	_anda_preto = create_tween()
	_anda_preto.tween_interval(maxf(daqui_a - segundos, 0.0))
	_anda_preto.tween_property(_preto, "modulate:a", 1.0, segundos)
	_anda_preto.tween_interval(0.25)
	_anda_preto.tween_property(_preto, "modulate:a", 0.0, 0.4)
	_anda_preto.tween_callback(_preto.hide)


func _lado_de(nome: String) -> float:
	return DA_ULTIMATE[2] if nome in _supremas else (LUGAR[nome][2] if LUGAR.has(nome) else HABILIDADE)


## Um ponto do desenho, preso ao canto de baixo do lado dos botões e afastado de Atacar conforme o tamanho escolhido.
func _no_lugar(nome: String, x: float, y: float) -> void:
	var b: BotaoAcao = _botoes[nome]
	var braco := Vector2(x - LUGAR["atacar"][0], y - LUGAR["atacar"][1]) * tamanho
	b.position = _centro_do_ataque() + braco * Vector2(lado, 1.0) - b.size / 2.0


## O meio de Atacar: o canto de baixo do lado dos botões.
func _centro_do_ataque() -> Vector2:
	var util := area()
	var longe := (DESENHO - Vector2(LUGAR["atacar"][0], LUGAR["atacar"][1])) * tamanho
	return Vector2(util.end.x - longe.x if lado > 0.0 else util.position.x + longe.x, util.end.y - longe.y - (90.0 if util.size.y > util.size.x else 0.0))


func _em_pe() -> bool:
	var janela := get_window().size
	return janela.y > janela.x


## A parte da tela sem recorte nem canto redondo.
func area() -> Rect2:
	var tela := get_viewport().get_visible_rect()
	if not OS.has_feature("mobile") and not OS.has_feature("web"):
		return tela
	var janela := Vector2(DisplayServer.window_get_size())
	var segura := Rect2(DisplayServer.get_display_safe_area())
	if janela.x < 1.0 or segura.size.x < janela.x * 0.5 or segura.size.y < janela.y * 0.5:  # o navegador nem sempre sabe
		return tela
	var e := tela.size / janela
	return tela.intersection(Rect2(segura.position * e, segura.size * e))


## Lado e tamanho escolhidos nas opções.
func por_botoes(o_lado: float, o_tamanho: float) -> void:
	lado = o_lado
	tamanho = o_tamanho
	_polegar.soltar()
	_polegar.a_direita = lado < 0.0
	AlvoDeFora.lado_livre = lado
	_arrumar()


## A letra das opções mudou: refaz a de tudo o que já está montado.
func por_letra(vezes: float) -> void:
	Estilo.letra = vezes
	Estilo.crescer(self)
	_arrumar()


func mostrar_quadros(sim: bool) -> void:
	_quadros.visible = sim
	_dizer_os_quadros()


## A Godot conta-os a cada segundo; o rótulo só muda com a conta.
func _dizer_os_quadros() -> void:
	var texto := "%d por segundo" % roundi(Engine.get_frames_per_second())
	if _quadros.visible and _quadros.text != texto:
		_quadros.text = texto


## Quanto cresce o que se desenha por cima do mundo. A Godot já estica tudo com a janela: num celular tem de ser assim, por causa
## do dedo, mas num monitor grande a luta ficava tapada. Passado o tamanho do desenho, os botões crescem menos do que a tela.
## As páginas cheias continuam a encher a tela: só encolhe o que está à mostra a jogar.
static func escala_da_tela(janela: Vector2, densidade: float, de_toque: bool, a_jogar: bool) -> float:
	if janela.y > janela.x:
		return 1.75
	var alto := maxf(janela.y, 1.0) / maxf(densidade, 1.0)  # em pontos, não em pontinhos do ecrã denso
	if de_toque or alto < DESENHO.y:
		var comprida := clampf(janela.aspect() / DESENHO.aspect(), 1.0, 1.28)
		return comprida * (_menos(alto, TOQUE_ATE) if a_jogar else 1.0)
	return _menos(alto, DESENHO.y) if a_jogar else 1.0


static func _menos(alto: float, ate: float) -> float:
	return pow(minf(ate / alto, 1.0), 0.75)


func _arrumar() -> void:
	# em pé a tela é estreita: aumenta tudo, senão o botão fica menor que o dedo
	var janela := get_window()
	var em_pe := _em_pe()
	# deitada e comprida (celular), a tela tem sempre 1280 de largura: senão botão e letra encolhiam com a altura
	var vezes := escala_da_tela(Vector2(janela.size), DisplayServer.screen_get_scale(janela.current_screen), DisplayServer.is_touchscreen_available(), _jogo.visible)
	if not is_equal_approx(janela.content_scale_factor, vezes):
		janela.content_scale_factor = vezes
	var tela := get_viewport().get_visible_rect().size
	var util := area()
	for nome: String in _botoes:
		(_botoes[nome] as BotaoAcao).medir(_lado_de(nome) * tamanho)
	for nome: String in LUGAR:
		_no_lugar(nome, LUGAR[nome][0], LUGAR[nome][1])
	# os globos, no meio de baixo; botões maiores empurram-nos para o outro lado
	var meio := util.get_center().x
	var pede := 0.0
	if not em_pe:
		var beira := _centro_do_ataque().x - lado * (LUGAR["atacar"][0] - LUGAR["beber"][0] + LUGAR["beber"][2] / 2.0 + 6.0) * tamanho
		pede = maxf(0.0, _medidor.size.x / 2.0 - absf(beira - meio))
	var y := util.end.y - 60.0
	if em_pe:
		y = util.end.y - 90.0 - (DESENHO.y - DA_ULTIMATE[1]) * tamanho - 156.0
	_medidor.position = Vector2(meio - pede * lado, y) - _medidor.size / 2.0
	_por_a_barra()
	_uso.size = Vector2(184, 84)
	_uso.position = Vector2(_medidor.position.x + (_medidor.size.x - _uso.size.x) / 2.0, _medidor.position.y - _uso.size.y - 12.0)
	_polegar.descanso = Vector2(util.position.x + 193.0 if lado > 0.0 else util.end.x - 193.0, util.end.y - 145.0)
	_minimapa.position = Vector2(util.end.x - 74.0, util.position.y + 76.0) - _minimapa.size / 2.0
	_do_livro.position = Vector2(util.end.x - 190.0, util.position.y + 58.0) - _do_livro.size / 2.0
	_chefe.size.x = 420.0
	_chefe.position = Vector2(meio - _chefe.size.x / 2.0, util.position.y + (0.0 if not em_pe else 200.0))
	_medidor_do_evento.size = Vector2(_chefe.size.x, 62)
	_medidor_do_evento.position = _chefe.position + Vector2(0, 4)
	_medidor_das_ondas.position = _chefe.position
	_faixa.size = Vector2(tela.x, 130)
	_faixa.position = Vector2(0, tela.y * 0.24 if not em_pe else 440.0)
	_quadros.position = util.position + Vector2(24, 12)
	_onde.position.y = util.position.y + 14.0
	for l: Label in [_onde, _objetivo]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if l == _objetivo else TextServer.AUTOWRAP_OFF
		l.size.y = 30.0
	_por_o_objetivo()
	_anuncio.set_meta("cabe", tela.x - (2.0 * 290.0 if not em_pe else 30.0))  # entre os cantos: o relógio do mapa fica livre
	_anuncio.size = Vector2(tela.x, 60)
	_anuncio.position = Vector2(0, tela.y * 0.24 if not em_pe else 520.0)
	var larg := minf(util.size.x - 60.0, 700.0)
	_conselho.size = Vector2(larg, 40)
	_conselho.position = Vector2(meio - larg / 2.0, util.position.y + (84.0 if not em_pe else 300.0))
	_conselho.set_meta("alto", _conselho.position.y)
	_escondidos.tapam.assign(_botoes.values() + [_medidor, _minimapa, _do_livro])


## Borda fria que pisca quando ele apanha.
func _montar_ferida() -> void:
	_ferida.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_ferida.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := Shader.new()
	s.code = "shader_type canvas_item; uniform float forca = 0.0; void fragment() { vec2 p = abs(UV - 0.5) * 2.0; float b = smoothstep(0.55, 1.15, length(p * p)); COLOR = vec4(0.45, 0.07, 0.06, b * forca); }"
	var m := ShaderMaterial.new()
	m.shader = s
	_ferida.material = m
	_ferida.visible = false
	add_child(_ferida)


## Está ocupado o lugar do chefe, no alto da tela?
func _no_alto() -> bool:
	return _chefe.visible or _medidor_do_evento.visible or _medidor_das_ondas.visible


## Na beira da tela, no máximo duas marcas: quem corre, a flecha, o evento, o lugar por fazer. As outras esperam.
func _so_as_urgentes() -> void:
	var cabem := int(Dados.tabela("eventos")["regente"]["marcas_na_beira"])
	for ponta: Control in [de_fora, da_flecha, do_evento, convite]:
		if ponta.visible and not do_evento.ensaio:
			cabem -= 1
			ponta.visible = cabem >= 0


func _process(delta: float) -> void:
	var havia := _no_alto()
	_chefe.passo(delta)
	_medidor_do_evento.passo(delta, _chefe.visible)
	_medidor_das_ondas.passo(delta)
	if not get_tree().paused:
		_faixa.passo(delta)
	_conselho.position.y = _conselho.get_meta("alto", 84.0) + (52.0 if _medidor_das_ondas.visible else 0.0)  # por baixo das Almas
	if havia != _no_alto():
		_por_o_objetivo()
	_so_as_urgentes()
	_dizer_os_quadros()
	if not get_tree().paused and not _ensaio:
		_falar(delta)
	_dor = move_toward(_dor, 0.0, delta * 2.2)
	_ferida.visible = _dor > 0.01
	if _ferida.visible:
		(_ferida.material as ShaderMaterial).set_shader_parameter("forca", _dor * 0.85)
