class_name Direcional
extends Control
## Controle de polegar: nasce onde o dedo encosta (metade esquerda da tela, ou a direita com `a_direita`) e
## alimenta as mesmas ações do teclado, então o jogo só lê Input.get_vector().

const RAIO := 90.0
const ACOES: Array[StringName] = [&"esquerda", &"direita", &"cima", &"baixo"]

var a_direita := false
## Onde o aro espera o dedo. Quem o arruma é o HUD.
var descanso := Vector2.ZERO:
	set(v):
		descanso = v
		queue_redraw()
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


## Parado, um aro apagado diz onde pôr o polegar; andando, o aro nasce debaixo dele.
func _draw() -> void:
	var c := _centro if _dedo >= 0 else descanso
	if c == Vector2.ZERO:
		return
	Folhas.no_meio(self, "luta", "argola", c, RAIO * 2.0 if _dedo >= 0 else 150.0, Color(Estilo.TEXTO, 0.4 if _dedo >= 0 else 0.16))
	Folhas.no_meio(self, "luta", "orbe_vazio", _ponto if _dedo >= 0 else c, 72.0, Color(1, 1, 1, 0.9 if _dedo >= 0 else 0.55))
