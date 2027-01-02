class_name Rolo
extends Control
## Texto que pode ser mais alto do que o lugar dele: rola com o dedo, com a roda do rato ou no botão "Ver mais". A letra nunca encolhe para caber.
## O que se mostra vai em `dentro`. Rola por si, linha a linha: nenhuma se vê cortada ao meio.

const DO_BOTAO := 54.0
## Menos do que isto não é arrastar, é tocar.
const FOLGA := 14.0
const DA_RODA := 60.0

var dentro := VBoxContainer.new()
var mais := BotaoToque.new("Ver mais")
var _janela := Control.new()
var _rolado := 0.0
var _dedo := -1
var _andou := 0.0
var _de := 0.0
## O botão mora noutro lugar (`por_botao_em`): o texto fica com a altura toda.
var _fora := false
## Tocar no próprio texto também vira a página (só onde não há botões lá dentro).
var toca_e_vira := false


func _init(separa := 6) -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	custom_minimum_size.y = 90.0
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	_janela.clip_contents = true
	_janela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_janela)
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dentro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dentro.add_theme_constant_override("separation", separa)
	_janela.add_child(dentro)
	mais.name = "Ver mais"
	mais.custom_minimum_size = Vector2(170, DO_BOTAO)
	Estilo.por_letra(mais, 22)
	for e: String in ["normal", "hover", "pressed", "hover_pressed"]:
		mais.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	mais.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	mais.draw.connect(func() -> void:  # a seta diz para que lado
		var r := Rect2(mais.size.x - 24.0, mais.size.y / 2.0 - 9.0, 20, 20)
		Folhas.por(mais, "telas", "sobe", r if _no_fim() else Rect2(r.position, Vector2(r.size.x, -r.size.y)), Estilo.DESTAQUE))
	mais.tocado.connect(_virar)
	mais.hide()
	add_child(mais)
	resized.connect(_medir)
	dentro.minimum_size_changed.connect(_medir)
	# a arrumação pode vir depois da medida, e muda o sítio das linhas
	dentro.sort_children.connect(func() -> void: _acertar.call_deferred())


func _ready() -> void:
	_medir()


## Põe o "Ver mais" ao lado dos outros botões.
func por_botao_em(lugar: Control) -> void:
	_fora = true
	mais.reparent(lugar, false) if mais.get_parent() else lugar.add_child(mais)
	mais.size_flags_vertical = Control.SIZE_SHRINK_BEGIN


func ao_alto() -> void:
	_rolar(0.0)


## Há mais do que se vê?
func sobra() -> bool:
	return dentro.get_combined_minimum_size().y > size.y + 1.0


## Este ponto da tela está à vista, ou é de um botão que rolou para fora?
func mostra(ponto: Vector2) -> bool:
	return Rect2(Vector2.ZERO, _janela.size).has_point(_janela.get_global_transform_with_canvas().affine_inverse() * ponto)


func arrastou() -> bool:
	return absf(_andou) > FOLGA


func _alto() -> float:
	return maxf(size.y - (0.0 if _fora or not sobra() else DO_BOTAO + 4.0), 1.0)


func _medir() -> void:
	mais.visible = sobra()
	_janela.position = Vector2.ZERO
	_janela.size = Vector2(size.x, _alto())
	dentro.size = Vector2(size.x, dentro.get_combined_minimum_size().y)
	if not _fora:
		mais.size = Vector2(170, DO_BOTAO)
		mais.position = Vector2(size.x - 170.0, size.y - DO_BOTAO)
	_dizer()
	_acertar.call_deferred()


## O texto só sabe as linhas depois de arrumado.
func _acertar() -> void:
	if is_inside_tree():
		_rolar(_rolado if sobra() else 0.0)


## [alto, baixo] de cada linha de texto e de cada peça, em `dentro`: nenhuma se mostra cortada ao meio.
func _linhas(no: Control = dentro, y := 0.0) -> Array[Vector2]:
	var saida: Array[Vector2] = []
	for f: Node in no.get_children():
		var c := f as Control
		if c == null or not c.visible:
			continue
		if c is Label or c is RichTextLabel:
			var n: int = c.call("get_line_count")
			for i in n:
				saida.append(Vector2(y + c.position.y + c.size.y * i / n, y + c.position.y + c.size.y * (i + 1) / n))
		elif c.has_method("cortes"):
			for l: Vector2 in c.call("cortes"):
				saida.append(l + Vector2.ONE * (y + c.position.y))
		elif c is VBoxContainer or c is GridContainer:
			saida.append_array(_linhas(c, y + c.position.y))
		elif c.size.y > 0.0:
			saida.append(Vector2(y + c.position.y, y + c.position.y + c.size.y))
	return saida


func _fim() -> float:
	var sobram := maxf(dentro.get_combined_minimum_size().y - _alto(), 0.0)
	if sobram <= 0.0:
		return 0.0
	var fim := INF
	for l in _linhas():
		if l.x >= sobram - 0.5:
			fim = minf(fim, l.x)
	return fim if fim < INF else sobram


## Para no começo de uma linha, e a janela acaba no fim de outra.
func _rolar(para: float) -> void:
	para = clampf(para, 0.0, _fim())
	var linhas := _linhas()
	var de := 0.0
	for l in linhas:
		if l.x <= para + 0.5:
			de = maxf(de, l.x)
	if para >= _fim() - 0.5:  # uma peça mais alta do que a janela não tem linha onde parar
		de = para
	var ate := de + _alto()
	for l in linhas:
		if l.x < ate - 0.5 and l.y > ate + 0.5 and l.x > de + 0.5:
			ate = minf(ate, l.x)
	if ate - de < 24.0:  # nada cabe inteiro: antes cortado do que vazio
		ate = de + _alto()
	_janela.size.y = ate - de
	_rolado = de
	dentro.position.y = -de
	_dizer()


func _virar() -> void:
	Som.tocar("toque", -10.0)
	_rolar(0.0 if _no_fim() else _rolado + _janela.size.y)


func _no_fim() -> bool:
	return _rolado >= _fim() - 2.0


func _dizer() -> void:
	mais.text = ("Voltar acima" if sobra() and _no_fim() else "Ver mais") + "      "
	mais.queue_redraw()


func _input(evento: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var toque := evento as InputEventScreenTouch
	if toque:
		if toque.pressed and _dedo < 0 and mostra(toque.position):
			_dedo = toque.index
			_andou = 0.0
			_de = _rolado
		elif not toque.pressed and toque.index == _dedo:
			_dedo = -1
			if toca_e_vira and sobra() and not arrastou() and mostra(toque.position):
				_virar()
		return
	var puxa := evento as InputEventScreenDrag
	if puxa and puxa.index == _dedo:
		_andou += puxa.relative.y / get_global_transform_with_canvas().get_scale().y
		if arrastou():
			_rolar(_de - _andou)
		return
	var roda := evento as InputEventMouseButton
	if roda and roda.pressed and roda.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and mostra(roda.position):
		_rolar(_rolado + (DA_RODA if roda.button_index == MOUSE_BUTTON_WHEEL_DOWN else -DA_RODA))
