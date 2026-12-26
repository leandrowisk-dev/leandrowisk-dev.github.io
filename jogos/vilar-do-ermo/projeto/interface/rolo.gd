class_name Rolo
extends Control
## Texto que pode ser mais alto do que o lugar dele: rola com o dedo, com a roda do rato ou no botão "Ver mais". A letra nunca encolhe para caber.
## O que se mostra vai em `dentro`. Rola por si, e não pelo `ScrollContainer`, que só ouve o primeiro dedo.

const DO_BOTAO := 54.0
## Menos do que isto não é arrastar, é tocar.
const FOLGA := 14.0
const DA_RODA := 60.0

var dentro := VBoxContainer.new()
var mais := BotaoToque.new("Ver mais")
var _janela := ScrollContainer.new()
var _dedo := -1
var _andou := 0.0
var _de := 0.0
## O botão mora noutro lugar (`por_botao_em`): o texto fica com a altura toda.
var _fora := false


func _init(separa := 6) -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	custom_minimum_size.y = 90.0
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	_janela.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_janela.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_janela.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_janela)
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dentro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dentro.add_theme_constant_override("separation", separa)
	_janela.add_child(dentro)
	mais.name = "Ver mais"
	mais.custom_minimum_size = Vector2(170, DO_BOTAO)
	Estilo.por_letra(mais, 22)
	FichaDoHeroi.pintar(mais, false)
	mais.tocado.connect(_virar)
	mais.hide()
	add_child(mais)
	resized.connect(_medir)
	dentro.minimum_size_changed.connect(_medir)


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
	if not _fora:
		mais.size = Vector2(170, DO_BOTAO)
		mais.position = Vector2(size.x - 170.0, size.y - DO_BOTAO)
	_dizer()


func _fim() -> float:
	return maxf(dentro.get_combined_minimum_size().y - _janela.size.y, 0.0)


func _rolar(para: float) -> void:
	_janela.scroll_vertical = roundi(clampf(para, 0.0, _fim()))
	_dizer()


func _virar() -> void:
	Som.tocar("toque", -10.0)
	_rolar(0.0 if _no_fim() else _janela.scroll_vertical + _janela.size.y - 34.0)


func _no_fim() -> bool:
	return _janela.scroll_vertical >= _fim() - 2.0


func _dizer() -> void:
	mais.text = "Voltar acima" if sobra() and _no_fim() else "Ver mais"


func _input(evento: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var toque := evento as InputEventScreenTouch
	if toque:
		if toque.pressed and _dedo < 0 and mostra(toque.position):
			_dedo = toque.index
			_andou = 0.0
			_de = _janela.scroll_vertical
		elif not toque.pressed and toque.index == _dedo:
			_dedo = -1
		return
	var puxa := evento as InputEventScreenDrag
	if puxa and puxa.index == _dedo:
		_andou += puxa.relative.y / get_global_transform_with_canvas().get_scale().y
		if arrastou():
			_rolar(_de - _andou)
		return
	var roda := evento as InputEventMouseButton
	if roda and roda.pressed and roda.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and mostra(roda.position):
		_rolar(_janela.scroll_vertical + (DA_RODA if roda.button_index == MOUSE_BUTTON_WHEEL_DOWN else -DA_RODA))
