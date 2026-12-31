class_name Toque
extends RefCounted
## O dedo encostou neste botão? Vale para qualquer dedo.
## O Button comum só ouve o primeiro: com o polegar no direcional, o outro não apertaria nada.
## O mouse do computador também chega como toque (emulate_touch_from_mouse).

## Menos de metade dos 12 que separam os botões: dois nunca disputam o mesmo dedo.
const FOLGA := 5.0


static func preparar(botao: Button) -> void:
	botao.focus_mode = Control.FOCUS_NONE
	botao.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS


## `redondo`: conta a distância até o centro, com `FOLGA` a mais (polegar não é preciso).
static func encostou(botao: Button, evento: InputEvent, redondo := false) -> bool:
	var toque := evento as InputEventScreenTouch
	if toque == null or not toque.pressed or not botao.is_visible_in_tree():
		return false
	var ponto := botao.get_global_transform_with_canvas().affine_inverse() * toque.position
	if redondo:
		if ponto.distance_to(botao.size / 2.0) > botao.size.x / 2.0 + FOLGA:
			return false
	elif not Rect2(Vector2.ZERO, botao.size).has_point(ponto):
		return false
	botao.get_viewport().set_input_as_handled()
	return true


static func dentro(botao: Control, ponto: Vector2) -> bool:
	return Rect2(Vector2.ZERO, botao.size).has_point(botao.get_global_transform_with_canvas().affine_inverse() * ponto)


## Este dedo saiu da tela? (O dedo pode ter escorregado para fora do botão: vale do mesmo jeito.)
static func soltou(evento: InputEvent, dedo: int) -> bool:
	var toque := evento as InputEventScreenTouch
	return toque != null and not toque.pressed and toque.index == dedo
