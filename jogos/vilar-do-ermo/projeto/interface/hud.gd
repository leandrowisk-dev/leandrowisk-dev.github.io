class_name Hud
extends CanvasLayer
## Tela do jogo: vida, mana, nível, lacaios, botões, mapa, bolsa, avisos e painéis. Só escuta `Eventos` e devolve escolhas.

signal pediu(o_que: String)

## A tela do desenho tem 1280x720. O que é do polegar prende-se à borda de baixo e do lado dele; o que é de ler, à de cima.
const DESENHO := Vector2(1280, 720)
## [x, y, lado] de cada botão da luta no desenho; as habilidades vão por espaço da barra.
const LUGAR := {"atacar": [1174.0, 612.0, 156.0], "esquivar": [1024.0, 642.0, 100.0], "beber": [918.0, 600.0, 94.0], "corpo": [826.0, 512.0, 94.0]}
const DAS_HABILIDADES := [[1036.0, 530.0], [1114.0, 458.0], [1220.0, 458.0], [1026.0, 388.0]]
const HABILIDADE := 94.0
const DA_ULTIMATE := [934.0, 466.0, 112.0]
## Numa tela mais baixa do que isto as esferas encolhem; os botões, nunca.
const BAIXA := 640.0
## Quanto um texto pode esperar a vez, e quanto leva a surgir ou sumir.
const ESPERA_S := 14.0
const PERIGO_ESPERA_S := 2.0
const GUERRA_ESPERA_S := 5.0
const LUGAR_ESPERA_S := 8.0
const SOME_S := 0.25
var painel := Painel.new()
var ficha := FichaDoHeroi.new()
var arvore := TelaDaArvore.new()
var missoes := TelaDasMissoes.new()
var escolha := Escolha.new()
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
var _jogo := Control.new()
var _medidor := Esferas.new()
var _minimapa := Minimapa.new()
var _do_livro := BotaoDoLivro.new()
var _escondidos := GolpeEscondido.new()
## O livro: as abas por cima da página aberta.
var livro := Livro.new()
var _botoes: Dictionary = {}
## Um botão por habilidade que existe; à mostra, só as da barra dele.
var _habilidades := Classe.do_jogo(Classe.atual())
## A dela tem lugar próprio, no arco de fora, e só aparece depois de escrita.
var _ultimate: String = Classe.atual()["ultimate"]["habilidade"]
var _uso: BotaoToque
var _ferida := ColorRect.new()
var _dor := 0.0
var _anuncio := Estilo.nome("", 46)
var _conselho := Estilo.rotulo("", 31)
## O que se lê por cima da terra tem contorno grosso: na névoa clara o laranja sumia.
const CONTORNO := 11
var _onde := Estilo.nome("", 27)
var _objetivo := Estilo.rotulo("", 23)
var _numeros := Numeros.new()
var _chefe := BarraDoChefe.new()
## Aponta quem corre quando ela sai da vista. A cena diz quem é o frade.
var de_fora := AlvoDeFora.new()
var da_coluna := PontaDaColuna.new()
var da_flecha := PontaDaFlecha.new()
## O recado grande dela, e a linha que fica enquanto ela marcha.
var faixa := FaixaDaColuna.new()
var do_evento := PontaDoEvento.new()
var _medidor_do_evento := MedidorDoEvento.new()
## Lugar do campo por fazer, fora da vista.
var convite := ConviteDoLugar.new()
var _marcha := Estilo.rotulo("", 24, PontaDaColuna.VERMELHO.lightened(0.3))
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
	_jogo.add_child(_chefe)
	_jogo.add_child(_medidor_do_evento)
	_jogo.add_child(de_fora)
	_jogo.add_child(da_coluna)
	_jogo.add_child(da_flecha)
	_jogo.add_child(do_evento)
	_jogo.add_child(convite)
	_polegar.process_mode = Node.PROCESS_MODE_PAUSABLE
	_jogo.add_child(_polegar)
	_jogo.add_child(_medidor)
	for nome: String in ["atacar", "esquivar", "beber", "corpo"] + _habilidades:
		_botoes[nome] = BotaoAcao.criar(nome, _lado_de(nome))
		_jogo.add_child(_botoes[nome])
	(_botoes[_ultimate] as Control).hide()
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
	for l: Label in [_onde, _objetivo, _marcha, _anuncio, _conselho]:
		l.add_theme_constant_override("outline_size", CONTORNO)
		_jogo.add_child(l)
	_jogo.add_child(faixa)
	da_coluna.faixa = faixa
	convite.faixa = faixa
	do_evento.faixa = faixa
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
	add_child(escolha)
	for quem: String in patio:
		add_child(patio[quem])
	add_child(painel)
	add_child(opcoes)
	livro.pediu.connect(func(aba: String) -> void: pediu.emit(aba))
	add_child(livro)
	painel.escolheu.connect(func(botao: String) -> void: pediu.emit(botao))
	_escutar()
	get_viewport().size_changed.connect(_arrumar)
	_arrumar()


## A laje do botão de usar vem da folha da luta, com um fio de luz por baixo do nome.
static var _DO_USO := CaixaRelicario.nova("laje", Vector2(60, 60), 8.0, 0.0, "", "luta")


func _vestir_o_uso() -> void:
	Folhas.liso(_uso, "luta", Rect2(20, _uso.size.y - 13.0, _uso.size.x - 40.0, 4.0), Estilo.VERDE)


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
	Eventos.xp_ganha.connect(func(_q: int, _o: Vector3) -> void: _atualizar_heroi())
	Eventos.uso_mudou.connect(func(texto: String) -> void:
		_uso.visible = texto != ""
		_uso.text = texto
		Estilo.caber(_uso))
	Eventos.aviso.connect(func(texto: String, segundos: float) -> void: voz.pedir(Voz.Ordem.CONSELHO, texto, Estilo.TEXTO, segundos, ESPERA_S))
	Eventos.perigo.connect(func(texto: String, segundos: float) -> void: voz.pedir(Voz.Ordem.PERIGO, texto, Estilo.CALOR.lightened(0.45), segundos, PERIGO_ESPERA_S))
	Eventos.escureceu.connect(_escurecer)


func _atualizar_heroi() -> void:
	if heroi == null:
		return
	_medidor.xp = 1.0 if heroi.no_topo() else float(heroi.xp) / heroi.xp_para_subir()
	for h in _habilidades:
		(_botoes[h] as BotaoAcao).trancar(0 if heroi.aberta(h) else int(heroi.habilidades()[h]["nivel"]))
		(_botoes[h] as BotaoAcao).custo = heroi.custo(h)
	_por_a_barra()
	_do_livro.por_ver = heroi.novas + heroi.pontos
	if livro.visible:
		livro.atualizar(heroi)


## Cada espaço da barra no seu lugar, com o botão da habilidade que ele leva. O que o nível ainda não abriu não aparece.
func _por_a_barra() -> void:
	var barra: Array = heroi.espacos.slice(0, Arvore.espacos(heroi.nivel)) if heroi else Classe.a_mostra(Classe.atual())
	for h in _habilidades:
		if h == _ultimate:
			_no_lugar(h, DA_ULTIMATE[0], DA_ULTIMATE[1])
			(_botoes[h] as Control).visible = heroi != null and heroi.ultimate() == h
			continue
		var i := barra.find(h)
		(_botoes[h] as Control).visible = i >= 0 and (heroi == null or heroi.aberta(h))
		if i >= 0:
			_no_lugar(h, DAS_HABILIDADES[i][0], DAS_HABILIDADES[i][1])


## Mostra ou esconde o que só serve jogando.
func jogando(sim: bool) -> void:
	_jogo.visible = sim
	if sim:
		Folhas.soltar()


## `espera` = depois disso já não vale a pena dizer.
func anunciar(texto: String, cor := Estilo.TEXTO, segundos := 1.9, espera := LUGAR_ESPERA_S) -> void:
	voz.pedir(Voz.Ordem.LUGAR, texto, cor, segundos + 2.0 * SOME_S, espera)


## Uma linha da guerra que não pede o cartaz.
func dizer_da_guerra(texto: String, segundos: float, cor := PontaDaColuna.VERMELHO.lightened(0.45)) -> void:
	voz.pedir(Voz.Ordem.GUERRA, texto, cor, segundos, GUERRA_ESPERA_S)


## Telas que a primeira abertura montaria no meio do jogo: a de carregamento mostra uma de cada, por baixo do pano.
func telas() -> Array[String]:
	return ["letras", "coluna", "ferida", "bolsa", "atributos", "arvore", "builds", "missoes", "premio", "destino", "encaixe", "santuario", "aldara", "rui", "gravar", "bau", "pausa", "opcoes"]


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
		"coluna":
			jogando(true)
			da_coluna.ensaio = true
			do_evento.ensaio = true
			_medidor_do_evento.ensaio = true
			faixa.ensaio = true
			faixa._a = 1.0
			faixa.mostrar("0123456789", "0123456789", PontaDaColuna.VERMELHO, 9.0)
			dizer_marcha("0123456789")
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
		"builds":
			arvore.abrir(heroi, true, "Builds")
		"premio":
			var peca := Itens.feita("peito", 10, "couro_do_coveiro")
			var com_poder := Poderes.por(Itens.feita("peito", 10, "couro_do_coveiro", "lendario"), Poderes.itens().keys()[0], 0.5)
			escolha.abrir_pecas("", [peca, com_poder, com_poder], heroi, "Eram 26. 8 estavam nas casas")
		"destino":
			escolha.abrir_destino("", Dados.tabela("mundo")["conquista"]["escolha"])
		"encaixe":
			escolha.abrir_encaixe(heroi, "raro")
		"santuario":
			escolha.abrir_santuario(["descanso", "mare", "levar", "deixar"])
		"gravar":
			(patio["rui"] as TelaDoRui).abrir(heroi, mosteiro, "")
			(patio["rui"] as TelaDoRui).mostrar_aba(TelaDoRui.GRAVAR)
		"aldara", "rui", "bau":
			(patio[tela] as TelaDoPatio).abrir(heroi, mosteiro, "")
		"pausa":
			painel.abrir("Pausa", Estilo.TEXTO, ["Continuar", "Jogo novo"] as Array[String], ["Continuar", "Jogo novo"] as Array[String], ["Opções"] as Array[String], Dificuldade.padrao())
		"opcoes":
			opcoes.abrir()


## Fim do ensaio de uma tela.
func descansar() -> void:
	jogando(false)
	_ensaio = false
	_mostra.clear()
	voz.calar()
	_dor = 0.0
	da_coluna.ensaio = false
	do_evento.ensaio = false
	_medidor_do_evento.ensaio = false
	convite.ensaio = false
	faixa.ensaio = false
	faixa.calar()
	dizer_marcha("")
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
	for t: TelaDoPatio in patio.values():
		t.hide()
	painel.fechar()
	opcoes.hide()
	livro.hide()


## Um texto novo só entra depois de o anterior sair: dois rótulos nunca se veem juntos.
func _falar(delta: float) -> void:
	var vez := voz.passo(delta, faixa.quer(), _sossego())
	var rotulo: Label = null
	if not vez.is_empty():
		rotulo = _anuncio if vez["ordem"] == Voz.Ordem.LUGAR else _conselho
	var livre := faixa.modulate.a <= 0.0 or not faixa.visible
	for l: Label in [_anuncio, _conselho]:
		var fica := l == rotulo and is_same(_mostra.get(l, {}), vez)
		if not fica:
			l.modulate.a = move_toward(l.modulate.a, 0.0, delta / SOME_S)
		livre = livre and (fica or l.modulate.a <= 0.0)
	faixa.cede = not vez.is_empty() or _anuncio.modulate.a > 0.0 or _conselho.modulate.a > 0.0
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
	return not _chefe.visible and (not is_instance_valid(faixa.jornada) or faixa.jornada.sem_luta >= FaixaDaColuna.CALMA_S)


## Pode vir um conselho agora, sem fazer fila?
func calado() -> bool:
	return voz.calada() and not faixa.na_tela() and _sossego()


## O aviso que está na tela agora.
func conselho() -> String:
	return _conselho.text if _conselho.modulate.a > 0.5 else ""


func dizer_onde(texto: String) -> void:
	if _onde.text != texto:
		_onde.text = texto


## Em tela baixa só cabe uma linha entre o minimapa e os botões: a tarefa toma o lugar do nome.
func _so_uma_linha() -> void:
	var baixa: bool = area().size.y < BAIXA and area().size.x > area().size.y
	var tapa: bool = baixa and _objetivo.text != ""
	_onde.self_modulate.a = 0.0 if tapa else 1.0
	_objetivo.position.y = _onde.position.y + (0.0 if baixa else 32.0 * Estilo.letra)


func dizer_objetivo(texto: String) -> void:
	if _objetivo.text != texto:
		_objetivo.text = texto
		_so_uma_linha()


## A guerra, enquanto há: uma linha debaixo do objetivo, "" = nada. Sem alarme (trégua), a linha é verde.
func dizer_marcha(texto: String, alarme := true) -> void:
	if _marcha.text == texto:
		return
	_marcha.text = texto
	_marcha.add_theme_color_override("font_color", PontaDaColuna.VERMELHO.lightened(0.3) if alarme else Estilo.VERDE)


## Quem está em jogo agora: as pontas, a faixa e a barra perguntam a ele.
func seguir(jornada: Jornada) -> void:
	mosteiro = jornada.mosteiro
	da_coluna.jornada = jornada
	convite.jornada = jornada
	do_evento.jornada = jornada
	_medidor_do_evento.jornada = jornada
	faixa.jornada = jornada
	_chefe.jornada = jornada
	_minimapa.seguir(jornada)
	_escondidos.frade = jornada.frade
	faixa.calar()
	voz.calar()
	var dele := jornada.frade as Frade
	(_botoes[_ultimate] as BotaoAcao).repor(dele.falta_a_ultimate(), float(dele.da_ultimate()["recarga_s"]))


## O cartaz da guerra: lugar e conselho esperam ele sair; ele espera o perigo.
func recado(titulo: String, linha: String, cor: Color, segundos: float) -> void:
	voz.filas[Voz.Ordem.GUERRA].clear()  # a notícia nova desmente a que esperava
	faixa.mostrar(titulo, linha, cor, segundos)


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
	return DA_ULTIMATE[2] if nome == _ultimate else (LUGAR[nome][2] if LUGAR.has(nome) else HABILIDADE)


## Um ponto do desenho, preso ao canto de baixo do lado dos botões e afastado de Atacar conforme o tamanho escolhido.
func _no_lugar(nome: String, x: float, y: float) -> void:
	var b: BotaoAcao = _botoes[nome]
	var braco := Vector2(x - LUGAR["atacar"][0], y - LUGAR["atacar"][1]) * tamanho
	b.position = _centro_do_ataque() + braco * Vector2(lado, 1.0) - b.size / 2.0


## O meio de Atacar: o canto de baixo do lado dos botões.
func _centro_do_ataque() -> Vector2:
	var util := area()
	var longe := (DESENHO - Vector2(LUGAR["atacar"][0], LUGAR["atacar"][1])) * Vector2(tamanho, maxf(tamanho * 0.9, 1.0))
	return Vector2(util.end.x - longe.x if lado > 0.0 else util.position.x + longe.x, util.end.y - longe.y - (90.0 if util.size.y > util.size.x else 0.0))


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


func _arrumar() -> void:
	# em pé a tela é estreita: aumenta tudo, senão o botão fica menor que o dedo
	var janela := get_window()
	var em_pe := janela.size.y > janela.size.x
	# deitada e comprida (celular), a tela tem sempre 1280 de largura: senão botão e letra encolhiam com a altura
	janela.content_scale_factor = 1.75 if em_pe else clampf(janela.size.x / maxf(janela.size.y, 1.0) / DESENHO.aspect(), 1.0, 1.28)
	var tela := get_viewport().get_visible_rect().size
	var util := area()
	for nome: String in _botoes:
		(_botoes[nome] as BotaoAcao).medir(_lado_de(nome) * tamanho)
	for nome: String in LUGAR:
		_no_lugar(nome, LUGAR[nome][0], LUGAR[nome][1])
	_por_a_barra()
	# as esferas, no meio de baixo; botões maiores empurram-nas para o outro lado
	var baixa := util.size.y < BAIXA
	_medidor.medir(112.0 if baixa else 136.0)
	var meio := util.get_center().x
	var pede := 0.0
	if not em_pe:
		var beira := _centro_do_ataque().x - lado * (LUGAR["atacar"][0] - LUGAR["beber"][0] + LUGAR["beber"][2] / 2.0 + 8.0) * tamanho
		pede = maxf(0.0, _medidor.size.x / 2.0 + 6.0 - absf(beira - meio))
	var y := util.end.y - (66.0 if baixa else 80.0)
	if em_pe:
		y = util.end.y - 90.0 - (DESENHO.y - DAS_HABILIDADES[3][1] + HABILIDADE / 2.0) * tamanho - 96.0
	_medidor.position = Vector2(meio - pede * lado, y) - _medidor.size / 2.0
	_uso.size = Vector2(184, 84)
	_uso.position = Vector2(_medidor.position.x + (_medidor.size.x - _uso.size.x) / 2.0, _medidor.position.y - _uso.size.y - 12.0)
	_polegar.descanso = Vector2(util.position.x + 193.0 if lado > 0.0 else util.end.x - 193.0, util.end.y - 145.0)
	_minimapa.position = Vector2(util.end.x - 100.0, util.position.y + 92.0) - _minimapa.size / 2.0
	_do_livro.position = Vector2(util.end.x - 234.0, util.position.y + 72.0) - _do_livro.size / 2.0
	_chefe.size.x = 504.0 if util.size.x >= 1240.0 else 470.0
	_chefe.position = Vector2(clampf(meio - _chefe.size.x / 2.0, util.position.x + 8.0, util.end.x - 290.0 - _chefe.size.x) if not em_pe else meio - _chefe.size.x / 2.0, util.position.y + (8.0 if not em_pe else 290.0))
	_medidor_do_evento.size = Vector2(_chefe.size.x, 62)
	_medidor_do_evento.position = _chefe.position + Vector2(0, 4)
	var linha := util.position.y + 172.0
	for l: Label in [_onde, _objetivo, _marcha]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.size = Vector2(420, 30)
		l.position = Vector2(util.end.x - 24.0 - l.size.x, linha)
		linha += (32.0 if l == _onde else 29.0) * Estilo.letra
	_so_uma_linha()
	_anuncio.size = Vector2(tela.x, 60)
	_anuncio.position = Vector2(0, tela.y * 0.24 if not em_pe else 520.0)
	var larg := minf(util.size.x - 60.0, 700.0)
	_conselho.size = Vector2(larg, 40)
	_conselho.position = Vector2(meio - larg / 2.0, util.position.y + (118.0 if not em_pe else 420.0))
	faixa.size = Vector2(larg, FaixaDaColuna.ALTO)
	faixa.position = _conselho.position + Vector2(0, 8)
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


## Na beira da tela, no máximo duas marcas: quem corre, a flecha, a coluna, o evento, o lugar por fazer. As outras esperam.
func _so_as_urgentes() -> void:
	var cabem := int(Dados.tabela("eventos")["regente"]["marcas_na_beira"])
	for ponta: Control in [de_fora, da_flecha, da_coluna, do_evento, convite]:
		if ponta.visible and not do_evento.ensaio:
			cabem -= 1
			ponta.visible = cabem >= 0


func _process(delta: float) -> void:
	_chefe.passo(delta)
	_medidor_do_evento.passo(delta, _chefe.visible)
	_so_as_urgentes()
	if not get_tree().paused and not _ensaio:
		_falar(delta)
	if not get_tree().paused or faixa.ensaio:
		faixa.passo(delta)
	_dor = move_toward(_dor, 0.0, delta * 2.2)
	_ferida.visible = _dor > 0.01
	if _ferida.visible:
		(_ferida.material as ShaderMaterial).set_shader_parameter("forca", _dor * 0.85)
