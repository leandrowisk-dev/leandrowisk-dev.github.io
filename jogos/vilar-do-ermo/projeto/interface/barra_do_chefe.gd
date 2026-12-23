class_name BarraDoChefe
extends Control
## Nome e vida do chefe, no alto da tela, enquanto ele estiver de pé.

var _chefe: Lutador
var _visto := 1.0


func _init() -> void:
	size = Vector2(430, 62)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func _ready() -> void:
	Eventos.chefe_chegou.connect(func(quem: Node3D) -> void:
		_chefe = quem as Lutador
		_visto = 1.0
		show())
	Eventos.partida_comecou.connect(func(_c: int, _m: int) -> void: hide())


func _process(delta: float) -> void:
	if not visible:
		return
	if not is_instance_valid(_chefe) or not _chefe.vivo() and _visto < 0.01:
		hide()
		return
	_visto = move_toward(_visto, float(_chefe.vida) / _chefe.vida_maxima, delta * 0.6)
	queue_redraw()


func _draw() -> void:
	if not is_instance_valid(_chefe):
		return
	var fonte := get_theme_default_font()
	draw_string_outline(fonte, Vector2(0, 24), _chefe.nome, HORIZONTAL_ALIGNMENT_CENTER, size.x, 28, 8, Color(0.03, 0.03, 0.04, 0.9))
	draw_string(fonte, Vector2(0, 24), _chefe.nome, HORIZONTAL_ALIGNMENT_CENTER, size.x, 28, Estilo.TEXTO)
	var b := Rect2(0, 34, size.x, 24)
	draw_rect(b.grow(5), Estilo.BORDA)
	draw_rect(b.grow(2), Color(0.075, 0.07, 0.085))
	var f := float(_chefe.vida) / _chefe.vida_maxima
	draw_rect(Rect2(b.position, Vector2(b.size.x * _visto, b.size.y)), Color(1, 0.93, 0.8, 0.75))
	draw_rect(Rect2(b.position, Vector2(b.size.x * f, b.size.y)), Color(0.78, 0.2, 0.16))
