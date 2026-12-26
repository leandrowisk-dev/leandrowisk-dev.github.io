class_name AlvoDeFora
extends Control
## Quem corre para chamar os outros saiu da vista: uma ponta âmbar em volta do frade diz para que lado ir.

const COR := Color(1.0, 0.66, 0.16)
const BORDA := Color(0.05, 0.03, 0.02)
## Quanto de cada lado da tela conta como fora (os cantos têm barra e botões).
const FOLGA := Vector2(0.1, 0.16)

## 1 = os botões da luta estão à direita; -1 = à esquerda (opções).
static var lado_livre := 1.0

var frade: Node3D
var cor := COR
## Tamanho da ponta e distância dela ao frade (parte do lado menor da tela).
var tamanho := 30.0
var longe := 0.29
var _quem: WeakRef
var _aonde := Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()
	_escutar()


func _escutar() -> void:
	Eventos.mensageira_correu.connect(func(q: Node3D) -> void: _quem = weakref(q))
	Eventos.mensageira_parou.connect(func(_c: bool) -> void: _quem = null)


## Onde está o que se aponta, ou INF.
func _alvo() -> Vector3:
	var quem: Node3D = _quem.get_ref() if _quem else null
	return quem.global_position if quem != null and quem.is_inside_tree() else Vector3.INF


func _process(_delta: float) -> void:
	visible = _achar(_alvo())
	if visible:
		queue_redraw()


## Verdadeiro se está fora da vista; deixa em `_aonde` a direção na tela.
func _achar(alvo: Vector3) -> bool:
	var camera := get_viewport().get_camera_3d()
	if alvo == Vector3.INF or camera == null or frade == null or not frade.is_inside_tree():
		return false
	_aonde = na_tela(camera, alvo - frade.global_position)
	var p := camera.unproject_position(alvo + Vector3(0, 1.2, 0))
	return camera.is_position_behind(alvo) or not Rect2(size * FOLGA, size * (Vector2.ONE - FOLGA * 2.0)).has_point(p)


## Uma direção no chão, vista por esta câmera. Não usa a projeção: atrás da câmera ela sairia ao contrário.
static func na_tela(camera: Camera3D, no_chao: Vector3) -> Vector2:
	var b := camera.global_basis
	no_chao.y = 0.0
	return Vector2(no_chao.dot(b.x), -no_chao.dot(b.y)).normalized()


func _centro() -> Vector2:
	var meio := get_viewport().get_camera_3d().unproject_position(frade.global_position + Vector3(0, 0.9, 0))
	return meio + _aonde * minf(size.x, size.y) * longe


func _draw() -> void:
	_ponta(_centro() + _aonde * 6.0 * sin(Time.get_ticks_msec() * 0.011))


func _ponta(centro: Vector2) -> void:
	var lado := _aonde.orthogonal()
	for borda: Array in [[1.25, BORDA], [1.0, cor]]:
		var k: float = borda[0] * tamanho
		draw_colored_polygon(PackedVector2Array([centro + _aonde * k * 1.2, centro + lado * k - _aonde * k * 0.7, centro - _aonde * k * 0.25, centro - lado * k - _aonde * k * 0.7]), borda[1])
