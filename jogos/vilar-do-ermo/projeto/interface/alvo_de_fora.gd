class_name AlvoDeFora
extends Control
## Quem corre para chamar os outros saiu da vista: uma ponta âmbar em volta do frade diz para que lado ir.

const COR := Color(1.0, 0.66, 0.16)
const BORDA := Color(0.05, 0.03, 0.02)
## Quanto de cada lado da tela conta como fora (os cantos têm barra e botões).
const FOLGA := Vector2(0.1, 0.16)

var frade: Node3D
var _quem: WeakRef
var _aonde := Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()
	Eventos.mensageira_correu.connect(func(q: Node3D) -> void: _quem = weakref(q))
	Eventos.mensageira_parou.connect(func(_c: bool) -> void: _quem = null)


func _process(_delta: float) -> void:
	visible = _quem != null and _achar()
	if visible:
		queue_redraw()


## Verdadeiro se ela está fora da vista; deixa em `_aonde` a direção na tela.
func _achar() -> bool:
	var quem: Node3D = _quem.get_ref()
	var camera := get_viewport().get_camera_3d()
	if quem == null or not quem.is_inside_tree() or camera == null or frade == null:
		return false
	var p := camera.unproject_position(quem.global_position + Vector3(0, 1.2, 0))
	var meio := camera.unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	_aonde = (p - meio).normalized()
	return camera.is_position_behind(quem.global_position) or not Rect2(size * FOLGA, size * (Vector2.ONE - FOLGA * 2.0)).has_point(p)


func _draw() -> void:
	var meio := get_viewport().get_camera_3d().unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	var lado := _aonde.orthogonal()
	var pulo := 6.0 * sin(Time.get_ticks_msec() * 0.011)
	var centro := meio + _aonde * (minf(size.x, size.y) * 0.29 + pulo)
	for borda: Array in [[1.25, BORDA], [1.0, COR]]:
		var k: float = borda[0] * 30.0
		draw_colored_polygon(PackedVector2Array([centro + _aonde * k * 1.2, centro + lado * k - _aonde * k * 0.7, centro - _aonde * k * 0.25, centro - lado * k - _aonde * k * 0.7]), borda[1])
