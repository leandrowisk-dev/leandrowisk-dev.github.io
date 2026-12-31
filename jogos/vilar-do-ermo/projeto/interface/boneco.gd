class_name Boneco
extends Control
## O herói de corpo inteiro, vestido com o que tem agora, numa janela só dele: o vale por trás está desligado.
## Nasce ao abrir a tela e solta-se ao fechar. O dedo roda-o.

## Desenha-se um pouco maior do que se vê, para a borda ficar limpa; cada passo a mais pesa ao quadrado na memória de vídeo.
const FOLGA := 1.15
const NO_MAXIMO := 1.6
## Não roda com o dedo.
var preso := false
## De pé na cripta da página do herói: vista direita, sem perspetiva, com a luz da pintura.
var da_cripta := false
var _janela: SubViewport
var _ator: Ator
var _camera: Camera3D
var _dedo := -1
var _volta := 0.0
var _veste: Dictionary = {}


func _init() -> void:
	name = "Boneco"
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## `com`: uma peça ainda na bolsa, que ele experimenta por cima do que veste.
func mostrar(heroi: Heroi, com := {}) -> void:
	if _janela == null:
		_montar()
	for e: String in Itens.ENCAIXES:
		var peca: Dictionary = com if com.get("encaixe", "") == e else heroi.equipado.get(e, {})
		var veste := Itens.modelo(peca) if not peca.is_empty() else Ator.DE_BAIXO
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
	_janela.size = Vector2i(size * minf(get_viewport().get_final_transform().get_scale().x * FOLGA, NO_MAXIMO))
	add_child(_janela)
	var ar := WorldEnvironment.new()
	ar.environment = Environment.new()
	ar.environment.background_mode = Environment.BG_COLOR
	ar.environment.background_color = Color(0, 0, 0, 0)
	ar.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ar.environment.ambient_light_color = Color(0.62, 0.72, 0.78)
	ar.environment.ambient_light_energy = 0.75
	ar.environment.adjustment_enabled = true  # os sombreadores que a luta já montou (ver `Ceu`)
	_janela.add_child(ar)
	_camera = Camera3D.new()
	if da_cripta:
		_acender_a_cripta(ar.environment)
		_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		_camera.size = 2.25
		_camera.position = Vector3(0, 1.005, 6.4)
	else:
		_por_luz(Vector3(-32, 34, 0), Color(1.0, 0.93, 0.82), 1.5)
		_camera.fov = 20.0
		_camera.position = Vector3(0, 1.2, 6.4)
		_camera.rotation_degrees.x = -2.2
	_janela.add_child(_camera)
	_ator = Ator.new()
	_janela.add_child(_ator)
	_ator.carregar(Classe.atual()["slug"])


## A tocha alta à esquerda, o luar que recorta à direita, e as velas do chão, que mostram a barra da túnica. O lume dos mortos é do
## fundo pintado: uma luz verde por trás atravessa o pano e pinta de verde o fundo do capuz.
func _acender_a_cripta(ar: Environment) -> void:
	ar.ambient_light_color = Color(0.50, 0.55, 0.66)
	ar.ambient_light_energy = 0.26
	ar.adjustment_contrast = 1.28
	ar.adjustment_saturation = 1.2
	ar.adjustment_brightness = 1.0
	_por_luz(Vector3(-34, -38, 0), Color(1.0, 0.90, 0.78), 1.35)
	_por_luz(Vector3(-18, 128, 0), Color(0.60, 0.75, 1.0), 1.5)
	_por_luz(Vector3(22, -26, 0), Color(1.0, 0.76, 0.52), 0.42)


func _por_luz(graus: Vector3, cor: Color, forca: float) -> void:
	var luz := DirectionalLight3D.new()
	luz.light_color = cor
	luz.light_energy = forca
	luz.light_specular = 0.25 if da_cripta else 0.5
	luz.rotation_degrees = graus
	_janela.add_child(luz)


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
