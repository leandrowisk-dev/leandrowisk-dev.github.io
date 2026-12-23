class_name Painel
extends Control
## Painel central: abertura, pausa, vitória e derrota. Um título, algumas linhas e um ou dois botões.

signal escolheu(botao: String)

var _caixa := PanelContainer.new()
var _centro := CenterContainer.new()
var _coluna := VBoxContainer.new()
var _primeiro := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var veu := ColorRect.new()
	veu.color = Color(0.03, 0.03, 0.05, 0.22)
	veu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(veu)
	_centro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_centro)
	_caixa.add_theme_stylebox_override("panel", Estilo.caixa(Color(Estilo.FUNDO, 0.93), Estilo.BORDA, 16, 3, 30))
	_caixa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_centro.add_child(_caixa)
	_coluna.add_theme_constant_override("separation", 12)
	_coluna.alignment = BoxContainer.ALIGNMENT_CENTER
	_caixa.add_child(_coluna)
	resized.connect(_arrumar)
	_arrumar()
	hide()


## Deitado, o painel fica à direita; em pé, embaixo: o Venâncio continua à vista.
func _arrumar() -> void:
	_centro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if size.y > size.x:
		_centro.anchor_top = 0.46
	else:
		_centro.anchor_left = 0.42
	_centro.offset_left = 0.0
	_centro.offset_top = 0.0


func abrir(titulo: String, cor: Color, linhas: Array[String], botoes: Array[String]) -> void:
	for filho in _coluna.get_children():
		_coluna.remove_child(filho)
		filho.queue_free()
	var t := Estilo.rotulo(titulo, 58, cor)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_coluna.add_child(t)
	for i in linhas.size():
		var l := Estilo.rotulo(linhas[i], 30 if i == 0 else 27, Estilo.TEXTO if i == 0 else Estilo.TEXTO_FRACO)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 560
		_coluna.add_child(l)
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 22)
	_coluna.add_child(fila)
	for i in botoes.size():
		fila.add_child(_botao(botoes[i], i == 0))
	_primeiro = botoes[0]
	show()


func fechar() -> void:
	hide()
	_primeiro = ""


func _botao(texto: String, forte: bool) -> BotaoToque:
	var b := BotaoToque.new(texto)
	b.custom_minimum_size = Vector2(270, 104)
	b.add_theme_font_size_override("font_size", 34)
	var s := Estilo.caixa(Color(0.55, 0.3, 0.13) if forte else Estilo.FUNDO_CLARO, Estilo.CALOR if forte else Estilo.BORDA, 14, 3, 10)
	for estado: String in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(estado, s)
	b.tocado.connect(func() -> void: _escolher(texto))
	return b


func _escolher(texto: String) -> void:
	Som.tocar("toque", -8.0)
	escolheu.emit(texto)


func _unhandled_input(evento: InputEvent) -> void:
	if is_visible_in_tree() and _primeiro != "" and evento.is_action_pressed("confirmar") and not evento.is_echo():
		get_viewport().set_input_as_handled()
		_escolher(_primeiro)
