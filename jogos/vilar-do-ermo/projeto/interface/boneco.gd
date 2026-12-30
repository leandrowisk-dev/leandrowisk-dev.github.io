class_name Boneco
extends Control
## O herói de corpo inteiro, vestido com o que tem agora, numa janela só dele: o vale por trás está desligado.
## Nasce ao abrir a tela e solta-se ao fechar. O dedo roda-o.

## Não roda com o dedo.
var preso := false
var _janela: SubViewport
var _ator: Ator
var _camera: Camera3D
var _dedo := -1
var _volta := 0.0
var _veste: Dictionary = {}


func _init() -> void:
	name = "Boneco"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func mostrar(heroi: Heroi) -> void:
	if _janela == null:
		_montar()
	for e: String in Itens.ENCAIXES:
		var veste := Itens.modelo(heroi.equipado[e]) if heroi.equipado.has(e) else Ator.DE_BAIXO
		if veste != _veste.get(e, Ator.DE_BAIXO):
			_veste[e] = veste
			_ator.equipar(e, veste)
	for m in _ator.malhas:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	queue_redraw()


func soltar() -> void:
	if _janela:
		_janela.queue_free()
	_janela = null
	_ator = null
	_veste = {}
	_volta = 0.0


func _montar() -> void:
	_janela = SubViewport.new()
	_janela.own_world_3d = true
	# sempre: por omissão só desenha depois de ter sido vista, e o primeiro quadro abria vazio
	_janela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_janela.transparent_bg = true
	_janela.msaa_3d = Viewport.MSAA_2X
	_janela.scaling_3d_scale = RitmoDaHorda.INTEIRA  # os sombreadores que a luta já montou
	_janela.size = Vector2i(size * 1.6)
	add_child(_janela)
	var ar := WorldEnvironment.new()
	ar.environment = Environment.new()
	ar.environment.background_mode = Environment.BG_COLOR
	ar.environment.background_color = Color(0, 0, 0, 0)
	ar.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ar.environment.ambient_light_color = Color(0.62, 0.72, 0.78)
	ar.environment.ambient_light_energy = 0.75
	ar.environment.adjustment_enabled = true  # como no `Ceu`: os mesmos sombreadores
	_janela.add_child(ar)
	var luz := DirectionalLight3D.new()
	luz.light_color = Color(1.0, 0.93, 0.82)
	luz.light_energy = 1.5
	luz.rotation_degrees = Vector3(-32, 34, 0)
	_janela.add_child(luz)
	_camera = Camera3D.new()
	_camera.fov = 20.0
	_camera.position = Vector3(0, 1.2, 6.4)
	_camera.rotation_degrees.x = -2.2
	_janela.add_child(_camera)
	_ator = Ator.new()
	_janela.add_child(_ator)
	_ator.carregar(Classe.atual()["slug"])


func _process(_delta: float) -> void:
	if _janela and is_visible_in_tree():
		_ator.rotation.y = _volta + deg_to_rad(-10.0)
		queue_redraw()


func _draw() -> void:
	if _janela:
		draw_texture_rect(_janela.get_texture(), Rect2(Vector2.ZERO, size), false)


func _input(evento: InputEvent) -> void:
	if preso or not is_visible_in_tree():
		return
	var toque := evento as InputEventScreenTouch
	if toque and toque.pressed and Toque.dentro(self, toque.position):
		_dedo = toque.index
	elif toque and toque.index == _dedo:
		_dedo = -1
	var puxa := evento as InputEventScreenDrag
	if puxa and puxa.index == _dedo:
		_volta += puxa.relative.x * 0.012
