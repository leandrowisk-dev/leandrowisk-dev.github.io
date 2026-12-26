class_name Direcional
extends Control
## Controle de polegar: nasce onde o dedo encosta (metade esquerda da tela, ou a direita com `a_direita`) e
## alimenta as mesmas ações do teclado, então o jogo só lê Input.get_vector().

const RAIO := 90.0
const ACOES: Array[StringName] = [&"esquerda", &"direita", &"cima", &"baixo"]

var a_direita := false
var _dedo := -1
var _centro := Vector2.ZERO
var _ponto := Vector2.ZERO


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _unhandled_input(evento: InputEvent) -> void:
	if evento is InputEventScreenTouch:
		var toque := evento as InputEventScreenTouch
		if toque.pressed and _dedo < 0 and is_visible_in_tree() and (toque.position.x >= size.x * 0.5) == a_direita:
			_dedo = toque.index
			_centro = toque.position
			_ponto = _centro
		elif not toque.pressed and toque.index == _dedo:
			soltar()
		queue_redraw()
	elif evento is InputEventScreenDrag and (evento as InputEventScreenDrag).index == _dedo:
		_ponto = _centro + ((evento as InputEventScreenDrag).position - _centro).limit_length(RAIO)
		_aplicar((_ponto - _centro) / RAIO)
		queue_redraw()


func _notification(aviso: int) -> void:
	# o app saiu da frente: sem isto o personagem continua andando sozinho
	# (idem quando a tela some por baixo do dedo: pausa, painel de fim)
	if aviso in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_EXIT_TREE, NOTIFICATION_PAUSED] \
			or aviso == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree():
		soltar()


func soltar() -> void:
	if _dedo >= 0:
		_dedo = -1
		_aplicar(Vector2.ZERO)
		queue_redraw()


func _aplicar(v: Vector2) -> void:
	var forcas: Array[float] = [-v.x, v.x, -v.y, v.y]
	for i in ACOES.size():
		if forcas[i] > 0.0:
			Input.action_press(ACOES[i], forcas[i])
		else:
			Input.action_release(ACOES[i])


func _draw() -> void:
	if _dedo < 0:
		return
	draw_circle(_centro, RAIO, Color(1, 1, 1, 0.12))
	draw_arc(_centro, RAIO, 0, TAU, 48, Color(1, 1, 1, 0.45), 3.0, true)
	draw_circle(_ponto, 34.0, Color(1, 1, 1, 0.55))
