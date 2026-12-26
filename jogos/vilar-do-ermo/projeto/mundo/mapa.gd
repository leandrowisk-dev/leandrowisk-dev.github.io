class_name Mapa
extends Control
## Tela do mapa: a folha, o que se sabe do lugar escolhido, marcar destino e viajar. Quem abre pausa o jogo.

signal marcou(id: String)
signal viajou(id: String)
signal fechou

const TIPOS_DE_LOCAL := {"cemiterio": "Covas", "anta": "Anta", "moinho": "Moinho", "carvoaria": "Carvoaria", "ermida": "Ermida", "pedreira": "Pedreira", "arraial": "Arraial da vigia"}

var estado: EstadoDoMundo
var folha := FolhaDoMapa.new()
## Contas ganhas até aqui, para o aviso de força.
var contas_ganhas := 0
## Por que não dá para viajar agora ("" = dá).
var sem_viagem := ""
## Lugar -> o que os mortos contaram dele, linha por linha. Quem abre preenche.
var sabido: Dictionary = {}
## O que dizer de quem trama: {"coluna"|"fogo": {nome, linhas}}. O desenho vai em `folha.coluna` e `folha.fogo`.
var da_guerra: Dictionary = {}
## Cidade -> a guarda, ou há quanto tempo é da vila outra vez.
var das_cidades: Dictionary = {}
## Uma linha no alto da folha (a trégua). "" = nada.
var no_alto := ""
## Lugar do campo -> o que falta e o que se ganha, linha por linha.
var do_campo: Dictionary = {}
var _quadro := PanelContainer.new()
var _nome := Estilo.rotulo("", 34)
var _texto := Estilo.rotulo("", 25, Estilo.TEXTO_FRACO)
var _lista := GridContainer.new()
var _marcar: BotaoToque
var _viajar: BotaoToque
var _fechar: BotaoToque
var _caixa := VBoxContainer.new()
var _dos_lugares: Dictionary = {}


func _init(o_estado: EstadoDoMundo) -> void:
	name = "Mapa"
	estado = o_estado
	folha.estado = estado


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var veu := ColorRect.new()
	veu.color = Color(0.05, 0.045, 0.055, 0.96)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(veu)
	_quadro.add_theme_stylebox_override("panel", Estilo.caixa(Color(0.1, 0.08, 0.07), Estilo.BORDA, 8, 3, 5))
	add_child(_quadro)
	_quadro.add_child(folha)
	folha.tocou.connect(escolher)
	add_child(_caixa)
	_caixa.add_theme_constant_override("separation", 10)
	_lista.add_theme_constant_override("h_separation", 10)
	_lista.add_theme_constant_override("v_separation", 10)
	_caixa.add_child(_lista)
	for par: Array in [["mosteiro", "Mosteiro"]] + estado.regiao.lugares.map(func(l: Planta) -> Array: return [l.id, l.nome]):
		var b := _botao(par[1], 22)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tocado.connect(escolher.bind(par[0]))
		_dos_lugares[par[0]] = b
		_lista.add_child(b)
	_caixa.add_child(_nome)
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_caixa.add_child(_texto)
	_marcar = _botao("Marcar destino", 28)
	_marcar.tocado.connect(func() -> void: marcou.emit(folha.escolhido))
	_viajar = _botao("Viajar", 28)
	_viajar.tocado.connect(func() -> void: viajou.emit(folha.escolhido))
	_fechar = _botao("Fechar", 28)
	_fechar.tocado.connect(func() -> void: fechou.emit())
	_caixa.add_child(_viajar)
	var par_de_baixo := HBoxContainer.new()
	par_de_baixo.add_theme_constant_override("separation", 10)
	for b: BotaoToque in [_marcar, _fechar]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		Estilo.por_letra(b, 25)
		par_de_baixo.add_child(b)
	_caixa.add_child(par_de_baixo)
	resized.connect(_arrumar)
	# antes de ter largura o texto quebra letra por letra e a caixa cresce; quando ele se acerta, ela tem de voltar
	_caixa.minimum_size_changed.connect(_arrumar, CONNECT_DEFERRED)
	hide()


func abrir(jogador: Vector3, frente: Vector3, destino: String) -> void:
	folha.jogador = jogador
	folha.frente = frente
	folha.destino = destino
	show()
	_arrumar()
	folha.atualizar()
	escolher(destino if destino != "" else (da_guerra.keys()[0] if not da_guerra.is_empty() else _sugestao()))


## O primeiro lugar da ordem que ainda não é dele.
func _sugestao() -> String:
	for l in estado.regiao.lugares:
		if not estado.tomado(l.id):
			return l.id
	return "mosteiro"


func escolher(id: String) -> void:
	if not is_visible_in_tree():
		return
	folha.escolhido = id
	folha.queue_redraw()
	var linhas: Array[String] = []
	var l := estado.regiao.lugar(id)
	var viaja := id == "mosteiro"
	if l:
		_nome.text = l.nome
		if estado.tomado(id):
			viaja = true
			linhas.append(l.regra["nome"])
			linhas.append("É sua, desde a força %d." % estado.forca(id))
			linhas.append_array(das_cidades.get(id, []) as Array)
		else:
			linhas.append("%s, força %d: %s." % [l.regra["nome"], estado.forca(id), estado.aviso(id, contas_ganhas)])
			linhas.append_array(das_cidades.get(id, []) as Array)
			var n := estado.faltam(id)
			linhas.append(("Falta 1 quarteirão." if n == 1 else "Faltam %d quarteirões." % n) if n > 0 else "Falta o dobre na praça.")
		linhas.append_array(sabido.get(id, []) as Array)
	elif da_guerra.has(id):
		_nome.text = da_guerra[id]["nome"]
		linhas.append_array(da_guerra[id]["linhas"] as Array)
	elif id == "mosteiro":
		_nome.text = "São Romão do Ermo"
		linhas.append("Mosteiro em ruína, com Santuário.")
		linhas.append_array(das_cidades.get(id, []) as Array)
	else:
		for q in estado.regiao.locais.lista:
			if q["id"] == id:
				_nome.text = q["nome"]
				linhas.append(TIPOS_DE_LOCAL.get(q["tipo"], q["tipo"]))
				if do_campo.has(id):
					linhas.append_array(do_campo[id] as Array)
				else:
					linhas.append("Já esteve lá." if estado.visitas[id] == EstadoDoMundo.Visita.VISITADO else "Visto de longe.")
	if viaja and sem_viagem != "":
		linhas.append(sem_viagem)
	_texto.text = "\n".join(linhas)
	_caber()
	_nome.add_theme_color_override("font_color", Estilo.VERDE if l and estado.tomado(id) else Estilo.TEXTO)
	_viajar.visible = viaja
	_viajar.disabled = sem_viagem != ""
	_marcar.text = "Tirar destino" if folha.destino == id else "Marcar destino"
	Estilo.caber(_marcar)
	for outro: String in _dos_lugares:
		_vestir(_dos_lugares[outro], outro == id)


## O livro cresce com o que ele aprende: a letra diminui antes que os botões saiam da tela.
func _caber() -> void:
	var fonte := _texto.get_theme_font("font")
	var livre := _caixa.size.y - (164.0 if _viajar.visible else 80.0) - _lista.get_combined_minimum_size().y - _nome.get_combined_minimum_size().y - 40.0
	for letra: int in [Estilo.corpo(25), 27, 25, 23, 21, 19].filter(func(n: int) -> bool: return n <= Estilo.corpo(25)):
		_texto.add_theme_font_size_override("font_size", letra)
		var alto := fonte.get_multiline_string_size(_texto.text, HORIZONTAL_ALIGNMENT_LEFT, _caixa.size.x, letra).y + _texto.get_theme_constant("line_spacing") * _texto.text.count("\n")
		if alto * 1.06 <= livre:
			return


func _botao(texto: String, letra: int) -> BotaoToque:
	var b := BotaoToque.new(texto)
	b.custom_minimum_size = Vector2(0, 74)
	Estilo.por_letra(b, letra)
	b.clip_text = true
	b.resized.connect(Estilo.caber.bind(b))
	_vestir(b, false)
	return b


func _vestir(b: Button, forte: bool) -> void:
	var s := Estilo.caixa(Color(0.42, 0.25, 0.13) if forte else Estilo.FUNDO_CLARO, Estilo.CALOR if forte else Estilo.BORDA, 10, 3, 8)
	for estado_do_botao: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(estado_do_botao, s)


func _arrumar() -> void:
	const M := 18.0
	var razao := estado.regiao.tamanho.y / estado.regiao.tamanho.x
	if size.y > size.x:  # em pé: folha em cima, texto e botões embaixo
		_lista.columns = 2
		_texto.size_flags_vertical = Control.SIZE_FILL
		_quadro.position = Vector2(M, M + 40.0)
		_quadro.size = Vector2(size.x - M * 2.0, (size.x - M * 2.0) * razao)
		_caixa.position = Vector2(M, _quadro.position.y + _quadro.size.y + 14.0)
		_caixa.size = size - _caixa.position - Vector2(M, M + 30.0)
	else:
		_lista.columns = 2
		_texto.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var larg := minf(size.x - 440.0 - M * 3.0, (size.y - M * 2.0) / razao)
		_quadro.size = Vector2(larg, larg * razao)
		_quadro.position = Vector2(M, (size.y - larg * razao) / 2.0)
		_caixa.position = Vector2(larg + M * 2.0, M)
		_caixa.size = Vector2(size.x - larg - M * 3.0, size.y - M * 2.0)
	folha.queue_redraw()
